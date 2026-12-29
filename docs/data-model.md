# Data model

## Conventions

- UUIDv7 keys; times in UTC; the garage has its own timezone.
- Money is integer minor units plus a currency: KES 2,500.00 is `250000`, `KES`.
- Phone numbers use E.164.
- One `organizations` row is one garage. The MVP has exactly one row, created by a setup command. There is no `locations` table; settings such as timezone and booking rules belong to the organization.
- Every table that holds garage data has `organization_id` and a row-level security policy, so more garages can be added later.
- Configuration is deactivated, not deleted.

## Main tables

| Area | Tables |
|---|---|
| Identity | `organizations`, `users`, `memberships`, `invitations`, `sessions`, `password_reset_tokens`, `phone_numbers` |
| Configuration | `services`, `service_requirements`, `resources`, `resource_services`, `opening_hours`, `closures`, `resource_time_off` |
| Customers | `customers`, `vehicles`, `leads`, `consents` |
| Scheduling | `appointments`, `appointment_services`, `appointment_resources`, `booking_change_codes` |
| Calls | `conversations`, `conversation_transcripts` |
| Notifications | `notification_recipients`, `notifications`, `whatsapp_opt_outs` |
| Platform | `outbox_events`, `jobs`, `email_deliveries`, `webhook_receipts`, `audit_logs`, `usage_records`, `provider_quotas`, `service_tokens` |

## Relationships

```mermaid
erDiagram
  ORGANIZATION ||--o{ MEMBERSHIP : has
  USER ||--o{ MEMBERSHIP : holds
  ORGANIZATION ||--o{ SERVICE : offers
  ORGANIZATION ||--o{ RESOURCE : contains
  ORGANIZATION ||--o{ NOTIFICATION_RECIPIENT : notifies
  CUSTOMER ||--o{ VEHICLE : owns
  CUSTOMER |o--o{ CONVERSATION : has
  CUSTOMER ||--o{ APPOINTMENT : books
  ORGANIZATION ||--o{ APPOINTMENT : hosts
  APPOINTMENT ||--|{ APPOINTMENT_SERVICE : includes
  APPOINTMENT ||--|{ APPOINTMENT_RESOURCE : occupies
  RESOURCE ||--o{ APPOINTMENT_RESOURCE : "occupied by"
  APPOINTMENT ||--o{ BOOKING_CHANGE_CODE : "protected by"
  CONVERSATION ||--o{ BOOKING_CHANGE_CODE : requests
  CONVERSATION |o--o{ APPOINTMENT : produces
  CONVERSATION |o--o{ LEAD : produces
  NOTIFICATION_RECIPIENT |o--o{ NOTIFICATION : receives
  CUSTOMER |o--o{ NOTIFICATION : receives
```

## Customers and call channel

- Customers have no accounts, logins or sessions. Only staff have `users`.
- `conversations` has `channel` (`phone` or `browser`), the unique provider conversation ID, and an optional customer. A browser conversation starts with the details typed in the form (`caller_name`, `caller_phone`, `caller_email`, `caller_vehicle_registration`). A `customers` record is created only when the caller books or leaves an enquiry.
- `conversations.browser_token_hash` holds the hash of the cookie that lets the page read that one call's result. It expires after 24 hours.
- `customers.contact_verified` is false for details given in a browser call. These records are not merged automatically with existing customers.
- `appointments.reference` is a short random code, unique within the garage. With the vehicle registration, it finds an earlier booking on a browser call; it does not allow changes by itself.

## Booking change codes

`booking_change_codes` holds one row per code: organization, appointment, conversation, `code_hash` (keyed hash), `expires_at`, `attempts`, `verified_at` and `invalidated_at`.

- A change to an earlier booking is allowed only if a row for the same appointment and conversation has `verified_at` set and is not invalidated.
- A new code, or a change of the customer's email address, invalidates earlier codes.
- The code goes to `customers.email`. If it is empty, no code is sent and only staff can make the change.
- `audit_logs` records each change with who made it and how the customer was checked: `email_code`, `same_call`, `staff_callback` or `staff_in_person`. Changes the garage makes for its own reasons are recorded as `garage_initiated`.

## Appointments

```
pending -> confirmed -> checked_in -> in_progress -> completed
pending or confirmed -> cancelled        confirmed -> no_show
```

Bays and technicians are both `resources`. The database prevents double-booking:

```sql
EXCLUDE USING gist (resource_id WITH =, during WITH &&) WHERE (is_blocking)
```

Service names, durations and prices are copied at booking time. Availability is calculated, not stored.

## Notifications

| Table | Main fields |
|---|---|
| `notification_recipients` | organization, optional membership, channel (`pushover`, `email`, `whatsapp`), address (encrypted), opted_in_at, events, is_active |
| `notifications` | staff recipient or customer (exactly one), channel, event, appointment or lead, title, body, status, dedupe_key (unique), claim_id, provider_message_id, attempts, expires_at, error |

The address is a Pushover user or group key, an email address or an E.164 phone number. A person who uses two channels has two recipient rows, so each channel succeeds, fails and retries separately. WhatsApp recipients need `opted_in_at` before anything is sent.

Customer updates use `customers.phone`, `customers.email` and `customers.update_channel` (`whatsapp`, `email` or `none`). Permission is recorded in `consents` with the channel, time and source. `appointments.customer_call_needed` drives the **Call customer** mark; staff clear it after phoning.

`whatsapp_opt_outs` holds a keyed hash of each phone number that replied STOP. It has `organization_id`, because the garage sends from its own number and STOP applies to that number. It is checked before each booking update or staff notification.

```
queued -> claimed -> sent -> failed (reported later by WhatsApp)
             +--> queued (retry) or failed
queued --> expired
```
