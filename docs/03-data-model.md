# Data model

SalesPilot has its own PostgreSQL database. It shares no server, credentials or tables with n8n's database, in any environment.

## Conventions

- UUIDv7 primary keys, which PostgreSQL 18 generates natively.
- Every table has `created_at`; mutable tables also have `updated_at`.
- Every tenant table has `organization_id NOT NULL` and an RLS policy.
- Tenant foreign keys are composite, `(organization_id, x_id)`, so a row cannot point to another garage's record.
- Statuses are text with check constraints, which are easier to change than database enums.
- Configuration is deactivated rather than deleted, so history stays valid.

## Relationships

```mermaid
erDiagram
  ORGANIZATION ||--o{ LOCATION : has
  ORGANIZATION ||--o{ MEMBERSHIP : has
  USER ||--o{ MEMBERSHIP : holds
  LOCATION ||--o{ PHONE_NUMBER : receives
  LOCATION ||--o{ OPENING_HOURS : defines
  LOCATION ||--o{ CLOSURE : defines
  LOCATION ||--o{ RESOURCE : contains
  RESOURCE ||--o{ RESOURCE_TIME_OFF : has
  ORGANIZATION ||--o{ SERVICE : offers
  SERVICE ||--o{ LOCATION_SERVICE : "offered as"
  LOCATION ||--o{ LOCATION_SERVICE : offers
  SERVICE ||--o{ SERVICE_REQUIREMENT : needs
  RESOURCE ||--o{ RESOURCE_SERVICE : performs
  SERVICE ||--o{ RESOURCE_SERVICE : "performed by"
  CUSTOMER ||--o{ VEHICLE : owns
  CUSTOMER ||--o{ APPOINTMENT : books
  VEHICLE |o--o{ APPOINTMENT : for
  LOCATION ||--o{ APPOINTMENT : hosts
  APPOINTMENT ||--|{ APPOINTMENT_SERVICE : includes
  APPOINTMENT ||--|{ APPOINTMENT_RESOURCE : occupies
  RESOURCE ||--o{ APPOINTMENT_RESOURCE : "occupied by"
  CUSTOMER |o--o{ LEAD : becomes
  LEAD |o--o| APPOINTMENT : "converts to"
  CUSTOMER |o--o{ CONVERSATION : has
  CONVERSATION |o--o{ APPOINTMENT : produces
  CONVERSATION |o--o{ LEAD : produces
  CUSTOMER ||--o{ CONSENT : gives
  APPOINTMENT |o--o{ MESSAGE : triggers
```

## Entities

### Identity and tenancy

| Table | Main fields |
|---|---|
| `organizations` | name, status, country_code, default_currency, default_locale |
| `locations` | name, address, timezone, currency, locale, `booking_rules` columns (below) |
| `users` | email (unique), password_hash, name, locale, is_platform_admin. **Global** |
| `memberships` | user, role (`owner`, `manager`, `advisor`, `technician`), status. Unique per user and organization |
| `invitations` | email, role, invited_by, token_hash (unique), expires_at, accepted_at, revoked_at. One open invitation per email and organization |
| `sessions` | token_hash, user, active organization, expires_at, revoked_at. **Global** |
| `password_reset_tokens` | user, token_hash (unique), expires_at, used_at, revoked_at. **Global** |
| `phone_numbers` | E.164 number (globally unique), location, provider, status, fallback_number |

Booking rules on `locations`: slot_interval_minutes, min_notice_minutes, max_advance_days, cancellation_cutoff_minutes, auto_confirm.

### Garage configuration

| Table | Main fields |
|---|---|
| `services` | name, description, duration_minutes, buffer_minutes, price_type, price_minor, currency, is_active |
| `location_services` | location, service, optional duration and price overrides |
| `service_requirements` | service, resource_type, quantity |
| `resources` | location, type (`bay`, `technician`), name, optional membership, is_active |
| `resource_services` | which resources can perform which services |
| `opening_hours` | location, weekday, opens_at, closes_at (local time). Several rows allow split shifts |
| `closures` | location, period, reason |
| `resource_time_off` | resource, period, reason |

### Customers and sales

| Table | Main fields |
|---|---|
| `customers` | name, phone (unique per organization when present), email, locale, notes |
| `vehicles` | customer, registration (normalised), country_code, make, model, year. Registration unique per organization and country |
| `leads` | source, summary, interested service, status (`new`, `contacted`, `qualified`, `won`, `lost`), assigned_to, follow_up_at, lost_reason |
| `consents` | customer, purpose, channel, state, source, wording version, recorded_at. Append-only |

### Scheduling

| Table | Main fields |
|---|---|
| `appointments` | location, customer, vehicle, starts_at, ends_at, status, source, created_by, idempotency_key, version |
| `appointment_services` | service, with name, duration and price **copied at booking time** |
| `appointment_resources` | resource, `during` (range including buffer), is_blocking |

Status flow:

```
pending -> confirmed -> checked_in -> in_progress -> completed
   |           |
   +-----------+--> cancelled        confirmed --> no_show
```

`pending` also blocks the slot. `cancelled` and `no_show` release it.

The guarantee against double-booking:

```sql
EXCLUDE USING gist (resource_id WITH =, during WITH &&) WHERE (is_blocking)
```

Ranges are half-open `[start, end)`, so 09:00-10:00 and 10:00-11:00 do not clash. `version` stops two staff members silently overwriting each other's edits.

### Conversations and messages

| Table | Main fields |
|---|---|
| `conversations` | location, customer, channel, provider_conversation_id (unique), caller_number, started_at, duration_seconds, outcome, summary, cost |
| `conversation_transcripts` | conversation, content, expires_at. Separate, so it can be deleted without losing statistics |
| `message_templates` | event, channel, locale, body |
| `messages` | customer, appointment, channel, recipient, body, status, dedupe_key (unique), expires_at, attempts, next_attempt_at, claim_id, claimed_by (n8n execution), claimed_at, provider_id, error |

Message status flow:

```
queued -> claimed -> sent -> delivered
  ^          |         |
  |          |         +--> failed          provider reports non-delivery
  |          +--> failed                    permanent rejection
  |          +--> needs_review              result unknown; never resent automatically
  +----------+                              temporary rejection, retried up to a limit
queued --> expired or cancelled             too late, or appointment changed
```

- Claiming is one atomic update, so only one n8n execution can send a message.
- Each attempt gets a new `claim_id`, and results for an old claim are ignored.
- `expires_at` is set from the message type. A reminder expires before its appointment starts.

### Platform

| Table | Main fields |
|---|---|
| `outbox_events` | event type, version, payload, attempts, next_attempt_at, delivered_at |
| `jobs` | kind, payload, run_at, attempts, status, unique_key |
| `email_deliveries` | kind, optional user, optional invitation, recipient, encrypted_payload, status (`queued`, `sent`, `failed`, `expired`), attempts, next_attempt_at, expires_at, provider_id, error. **Global** |
| `webhook_receipts` | provider, external_id (unique together), received_at |
| `audit_logs` | actor, action, entity, before/after, IP address. Append-only |
| `usage_records` | metric (`voice_seconds`, `sms`, `n8n_execution`), quantity, source reference (unique per metric) |
| `provider_quotas` | provider, metric, limit, period, reset day, alert percentages. **Global** |
| `service_tokens` | name, token_hash, scopes, expires_at, last_used_at, revoked_at. **Global** |

`service_tokens` holds n8n's access tokens. Two can be active at once, so they can be rotated without downtime. Each environment has its own database, so its tokens work nowhere else.

`email_deliveries` is the email worker's queue and delivery log. `encrypted_payload` holds the reset or invitation token only until the email is sent, fails or expires, then is erased. The encryption key is kept outside the database. Errors are logged without the token or link.

Subscription and payment tables arrive in Phase 7.

## Tenant isolation

- The API connects as a role that does not own the tables and cannot bypass RLS.
- Each transaction sets the organization locally, so pooled connections cannot carry it over. If it is unset, no rows are visible.
- Some lookups happen before the garage is known: called number to location, conversation ID to location, message ID or SMS provider ID to organization, and invitation token hash to organization. Each uses a narrow database function that returns IDs only.
- The worker reads due items through the same kind of narrow function, then sets the tenant for each item.
- Migrations use a separate role.

## Availability calculation

1. Take opening hours in the location's timezone and subtract closures.
2. Work out total duration plus buffer for the chosen services.
3. Apply minimum notice, maximum advance and slot interval.
4. For each candidate, find free resources of every required type that can perform all chosen services.
5. Return slots only. Resources are assigned at booking, where the constraint makes the final decision.
