# API contracts

| Surface | Caller | Authentication |
|---|---|---|
| `/api/v1` | Dashboard | Session cookie, CSRF token, role check |
| `/customer/v1` | Customer app | No login. Starting a call: origin check and call limits. Reading a call's result or entering a booking code: cookie tied to that call |
| `/integrations/voice/v1` | ElevenLabs | Secret header; signature on post-call |
| `/integrations/automation/v1` | n8n | Limited, rotatable bearer token |
| `/integrations/whatsapp/v1` | Meta | Signature on each request; verify token at setup |

`/health/live` and `/health/ready` are public and expose no detail.

## Shared rules

- JSON in `snake_case`; ISO 8601 times with offset; money as `{ "amount_minor": 250000, "currency": "KES" }`.
- Errors use RFC 9457 with a stable `code`, such as `slot_unavailable`.
- Creating an appointment requires an `Idempotency-Key`.
- The MVP has one garage. The server gets it from the staff session, the conversation or, for public customer endpoints, its own configuration; never from the request.
- A record that does not exist, or belongs to another organization, returns 404.

## Dashboard

| Module | Endpoints |
|---|---|
| auth | `/auth/login`, `/auth/logout`, `/auth/me`, `/auth/password-reset`, `/auth/password-reset/confirm`, `/auth/invitations/accept` |
| organizations | `/organization`, `/members`, `/invitations` |
| catalog | `/services` |
| setup | `/opening-hours`, `/closures`, `/resources`; `/resources/{id}/time-off` |
| customers | `/customers`, `/customers/{id}/vehicles`, `/customers/{id}/history`, `/vehicles` |
| scheduling | `/availability`, `/appointments`, `/appointments/{id}/{confirm,reschedule,cancel,check-in,start,complete,no-show,customer-called}` |
| leads | `/leads`, `/leads/{id}/convert` |
| conversations | `/conversations`, `/conversations/{id}/transcript` |
| notifications | `/notification-recipients`, `POST /notification-recipients/{id}/test`, `GET /notifications` |
| analytics | `/analytics/summary` |

When a customer asks for a change, `reschedule`, `cancel` and edits to the booking or customer details require `customer_check`: `staff_callback` or `staff_in_person`. Changes made for the garage's own reasons send `garage_initiated`. A request without a value is refused with the code `customer_check_required`. The value is saved in the audit log.

## Permissions

| Action | Owner | Manager | Advisor | Technician |
|---|---|---|---|---|
| Organization settings, owner roles | Yes | - | - | - |
| Staff, services, hours, resources, notifications | Yes | Yes | - | - |
| Customers, leads, appointments | Yes | Yes | Yes | View appointments |
| Transcripts | Yes | Yes | Yes | - |
| Audit log | Yes | Yes | - | - |

## Customer app

| Endpoint | Purpose |
|---|---|
| `GET /garage` | Public: garage name, hours and phone number |
| `POST /calls` | Takes name, phone number, and optional email address and vehicle registration. Check limits, save the conversation, set the call cookie and return a short-lived WebRTC token |
| `GET /calls/current` | Outcome of the call in the cookie: service, time, status and booking reference; nothing from other calls |
| `POST /calls/current/booking-code` | Check the code typed by the customer, for the call in the cookie. Origin check and attempt limit |

There is no endpoint to list or search a customer's bookings, because the caller's identity is not verified.

## Voice

| Endpoint | Purpose |
|---|---|
| `POST /call-start` | Phone calls only (`POST /calls` does this for browser calls): check that the called number is the garage's; return greeting and details |
| `POST /tools/list-services` | Services and prices the agent may quote |
| `POST /tools/find-slots` | A few available slots |
| `POST /tools/book-appointment` | Book, or return alternatives; includes whether the customer agreed to updates |
| `POST /tools/request-booking-code` | Find an earlier booking and email a code to the address saved with it |
| `POST /tools/verify-booking-code` | Phone calls: check the code the caller reads out |
| `POST /tools/get-appointment` | Details of the booking, after the code is accepted |
| `POST /tools/reschedule-appointment`, `/tools/cancel-appointment` | Change the date, time or service, or cancel, after the code is accepted |
| `POST /tools/update-booking-details` | Change the name, phone number or vehicle registration, after the code is accepted; refuses email changes |
| `POST /tools/create-lead` | Record an enquiry or callback request |
| `POST /post-call` | Transcript, outcome, duration; repeats are harmless |

These tools serve both channels. `request-booking-code` needs caller ID and vehicle registration on a phone call, or booking reference and vehicle registration on a browser call. It accepts no email address. Attempts are limited, and the answer is always the same, whether or not a code was sent, so it does not reveal that a booking exists.

The server checks for an accepted code on every read or change of an earlier booking and otherwise returns `verification_required`; the agent cannot skip this. The agent then offers staff help through a transfer or `create-lead`. Bookings made in the same conversation need no code. On a browser call the code is typed on the page, so it does not reach the agent or the transcript.

Expected problems return HTTP 200 with a result code, so the agent can respond naturally.

## Automation

| Endpoint | Purpose |
|---|---|
| `POST /notifications/{id}/claim` | Get the claim ID, channel, recipient address, title, text and, for WhatsApp, the template name and variables |
| `POST /notifications/{id}/result` | Report `sent` or `failed` with the claim ID and the provider's message ID if there is one |

The claim is refused if the booking has changed since, or the person has opted out.

`sent` means the provider accepted the message, not that it was read.

Event sent to n8n, signed with a short-lived JWT:

```json
{
  "id": "0198...",
  "type": "notification.requested",
  "version": 1,
  "occurred_at": "2027-01-15T09:00:00Z",
  "data": { "notification_id": "..." }
}
```

## WhatsApp

| Endpoint | Purpose |
|---|---|
| `GET /webhook` | Meta's one-time address verification |
| `POST /webhook` | Delivery failures, matched by provider message ID, and STOP replies; repeats are harmless |

Other replies are discarded without storing their content.
