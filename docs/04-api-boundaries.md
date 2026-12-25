# API boundaries

Four surfaces with separate authentication, so a leaked key for one cannot be used on another. All are reachable from the internet in production, because n8n Cloud and ElevenLabs are external.

| Surface | Caller | Authentication |
|---|---|---|
| `/api/v1` | React dashboard | Session cookie, CSRF token, role check |
| `/integrations/voice/v1` | ElevenLabs | Secret header for call start and tools; signature for post-call webhook |
| `/integrations/automation/v1` | n8n | Limited, rotatable bearer token |
| `/integrations/sms/v1` | SMS provider | Provider signature if available, otherwise a secret URL |

`/health/live` and `/health/ready` are separate and expose no detail.

## Shared rules

- JSON with `snake_case`; times are ISO 8601 with an offset; money is `{ "amount_minor": 250000, "currency": "KES" }`.
- Errors use RFC 9457 problem details with a stable `code`, such as `slot_unavailable`.
- Lists use cursor pagination.
- Creating an appointment requires an `Idempotency-Key`; repeating it returns the original result.
- Another garage's record returns 404, not 403, so its existence is not revealed.
- The active organization comes from the session, never from the request body.
- Breaking changes need a new version.
- Integration surfaces have rate limits and request size limits. Failed authentication is logged and raises an alert when repeated.
- IP addresses are never the main check. n8n Cloud's are shared and can change.

## Dashboard: `/api/v1`

| Module | Endpoints |
|---|---|
| auth | `POST /auth/login`, `/auth/logout`, `/auth/password-reset`, `/auth/password-reset/confirm`, `/auth/invitations/accept`; `GET /auth/me`; `POST /auth/switch-organization` |
| organizations | `GET, PATCH /organization`; `/locations`; `/members`; `/invitations`, `POST /invitations/{id}/{resend,revoke}` |
| catalog | `/services`; `/locations/{id}/services` |
| scheduling setup | `/locations/{id}/opening-hours`, `/closures`, `/resources`; `/resources/{id}/time-off` |
| customers | `/customers`; `/customers/{id}/vehicles`; `/customers/{id}/history`; `/customers/{id}/consents` |
| vehicles | `/vehicles`, `/vehicles/{id}` |
| scheduling | `GET /availability`; `GET, POST /appointments`; `GET, PATCH /appointments/{id}`; `POST /appointments/{id}/{confirm,reschedule,cancel,check-in,start,complete,no-show}` |
| leads | `GET, POST /leads`; `GET, PATCH /leads/{id}`; `POST /leads/{id}/convert` |
| conversations | `GET /conversations`, `/conversations/{id}`, `/conversations/{id}/transcript` |
| notifications | `/message-templates`; `GET /messages`; `POST /messages/{id}/retry` |
| analytics | `GET /analytics/summary` |

Status changes are explicit actions rather than a general `PATCH`, because each has its own rules, permissions and events.

### Password reset rules

- `POST /auth/password-reset` always returns the same response, takes similar time for unknown accounts, and is rate limited by email and IP address.
- `POST /auth/password-reset/confirm` accepts the token and new password. Every invalid, expired or used token returns the same error.
- Tokens are random, single use and valid for 30 minutes by default. The period is a setting.
- The link uses the configured dashboard address, never the request's `Host` header. The token sits after `#`, so it does not reach server logs.
- Requests, completions and delivery failures are recorded without the token.
- No password-reset event, token or link is sent to n8n.

### Invitation rules

- Links follow the password-reset rules for randomness, single use, `#` placement, dashboard address and logging. They are valid for 7 days by default, which is a setting.
- Acceptance takes only the token and account details. The organization, role and email come from the stored invitation, never from the request.
- Creating and resending are rate limited per organization, so the service cannot be used to send spam.
- No invitation event, token or link is sent to n8n.

### Permissions

| Action | Owner | Manager | Advisor | Technician |
|---|---|---|---|---|
| Organization settings, owner roles | Yes | - | - | - |
| Staff, services, hours, resources | Yes | Yes | - | - |
| Customers, leads, appointments | Yes | Yes | Yes | View appointments |
| Transcripts | Yes | Yes | Yes | - |
| Audit log | Yes | Yes | - | - |

## Voice: `/integrations/voice/v1`

| Endpoint | Purpose |
|---|---|
| `POST /call-start` | Identify the location and return greeting, language and garage details |
| `POST /tools/list-services` | Services and prices the agent may quote |
| `POST /tools/find-slots` | At most a few slots, with speakable local times |
| `POST /tools/book-appointment` | Book, or return alternatives |
| `POST /tools/find-appointment` | Find the caller's upcoming booking after verification |
| `POST /tools/reschedule-appointment`, `/tools/cancel-appointment` | Change a verified booking |
| `POST /tools/create-lead` | Take a message or enquiry |
| `POST /post-call` | Transcript, outcome, duration |

- Caller ID can be faked. Changing or hearing about a booking also requires a matching vehicle registration, and tools never read out stored personal details.
- Tools call the same services as the dashboard, so the rules are identical.
- Expected problems return HTTP 200 with a result such as `slot_unavailable`, so the agent can respond naturally.
- Attempts and bookings per call are limited.
- Call start and tools use a secret header. Each environment has its own secret, and two are accepted during rotation.
- Post-call requests are rejected unless the `ElevenLabs-Signature` header and its timestamp are valid.
- The post-call webhook is stored and acknowledged with HTTP 200, then processed by the worker. Repeats also return 200.
- Audio webhooks are disabled. If audio arrives anyway, it is discarded.

## Automation: `/integrations/automation/v1`

| Endpoint | Purpose |
|---|---|
| `POST /messages/{id}/claim` | Obtain permission to send. Returns a claim ID, recipient and text; refused if already claimed, expired or no longer relevant |
| `POST /messages/{id}/result` | Record `sent` with the provider ID, or `failed` as temporary or permanent |

- The claim includes n8n's execution ID. The same execution can repeat it and get the same answer; any other execution is refused.
- The result must include the claim ID. Repeating the same result has no further effect.
- The token cannot list messages, read customers or change appointments.
- If n8n stops after claiming a message, whether it was sent is unknown. The message is flagged for review rather than resent automatically.

## SMS delivery reports: `/integrations/sms/v1`

| Endpoint | Purpose |
|---|---|
| `POST /delivery-reports` | Record delivered or failed, matched by the provider's message ID |

Reports come directly from the provider, not through n8n. Unknown message IDs are logged and ignored. Repeated or out-of-order reports never move a status backwards. If the provider cannot sign requests, the path includes a secret and is hidden from logs.

### Events sent to n8n

```json
{
  "id": "0198...",
  "type": "message.requested",
  "version": 1,
  "occurred_at": "2027-01-15T09:00:00Z",
  "organization_id": "...",
  "data": { "message_id": "...", "channel": "sms" }
}
```

- `message.requested` is the only event n8n needs in the MVP.
- `appointment.*`, `lead.created` and `conversation.completed` are recorded for later integrations.
- Payloads carry IDs. n8n receives the phone number and text only when it claims a message.
- Events are sent to the configured n8n production webhook URL, not n8n's temporary test URL.
- The `Authorization` header carries a JWT that expires within minutes and contains the event ID, message ID, environment and intended receiver. n8n's Webhook node checks it before the workflow starts.
- The workflow checks that these values match the body and its own environment, then claims the message using the ID.
- A repeated or altered event cannot send a message twice or change its content, because FastAPI controls the claim.
- n8n answers immediately. That means "received", not "sent".
- The contract is identical for self-hosted n8n and n8n Cloud, and automated tests cover it.

## Module rules

- A module uses another module's service functions, never its tables or models directly.
- Routers handle HTTP only; business rules live in services.
- `integrations/` translates provider formats and contains no business rules.
- An automated import check in CI enforces this.
