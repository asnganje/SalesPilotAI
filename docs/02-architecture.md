# Architecture

## Production

```
 Caller                                          Garage staff
   | phone                                            | browser
 Kenyan carrier / virtual number (UNCONFIRMED)        |
   | SIP (TCP or TLS)                                 |
 ElevenLabs Cloud                                     |
   | HTTPS: call start, tools, post-call              |
===|==================================================|======== our Docker host
   +--------------------> Caddy <---------------------+
                            |-- static React files
                            v
                        FastAPI API ----> PostgreSQL <---- Worker
                         ^       ^        (private)          |
=========================|=======|===========================|========
        claim and status |       | delivery reports          | signed events
                         |       |                           v
                         |   SMS provider <------------- n8n Cloud
                         +-----------------------------------+
```

Not shown: the email worker, which reads its jobs from PostgreSQL and sends account emails through an email provider.

Everything crossing a `===` line uses HTTPS over the public internet and is authenticated.

## Local development

```
 Browser --> frontend container --> API container --> salespilot-db container
                                     ^    ^                 ^
             tunnel (voice only) ----+    |                 |
               ^                          |            Worker container
 ElevenLabs Cloud                         | claim           | signed events
 (development agent)                      |                 v
                                   existing self-hosted n8n (own PostgreSQL)
                                          |
                                     SMS sandbox or simulator
```

The existing n8n installation stays a separate Docker Compose project. SalesPilot connects to it and never manages it.

## Responsibilities

| Component | Owns | Must not do |
|---|---|---|
| FastAPI API | Business rules, booking validation, permissions, garage isolation, all data writes | Long-running work inside a request |
| Worker | Outbox delivery, reminders, recovery checks, quota alerts, retention clean-up | Hold rules that differ from the API's |
| Email worker | Delivering account and system emails, retries, failure logging | Create or validate reset or invitation tokens, change passwords or memberships, send appointment messages |
| PostgreSQL (SalesPilot) | The only source of truth for appointments, customers and message status | Be reachable from the internet, or be shared with n8n |
| n8n | Business workflow orchestration, SMS delivery, appointment-related messages, external services | Handle password resets or staff invitations, access the application database, decide business rules, or be a source of truth |
| ElevenLabs | Speech and conversation | Choose the garage, calculate slots, invent prices |
| React and Tailwind dashboard | Presentation | Be trusted for authorization |

The API, worker and email worker share one codebase and image, started with different commands.

**ElevenLabs calls FastAPI directly, never through n8n.** Routing calls through n8n would add delay, consume execution quota and add another point of failure to a live call.

## Switching between self-hosted n8n and n8n Cloud

FastAPI knows n8n only through one small adapter and this contract:

1. FastAPI sends a signed event to a configured URL.
2. The workflow claims the message from a configured FastAPI URL.
3. The workflow sends it and reports the result.

| What changes | Where it is set |
|---|---|
| n8n webhook URL | FastAPI environment configuration |
| Event signing key | FastAPI secret; the matching public key is an n8n credential |
| n8n's access token for FastAPI | n8n credential |
| SMS provider account | n8n credential |
| FastAPI base URL used by workflows | A `Config` node at the start of each workflow, filled in by the deployment script |
| Quotas and send rate | Configuration and the `provider_quotas` table |

No application code or workflow logic changes. Portability rules for workflows are in [06](06-licensing-security-deployment.md#n8n-self-hosted-and-cloud).

The `Config` node is used because custom variables (`$vars`) are not available on self-hosted Community or Cloud Starter, and `$env` on Cloud is unconfirmed. It holds no secrets.

The callback URL is never sent inside an event. Otherwise, a forged event could direct n8n's token to an attacker.

## Key flows

### Inbound call

1. The caller dials the garage's virtual number, or the garage forwards its existing line to it.
2. ElevenLabs sends our call-start webhook the called number, caller number and conversation ID.
3. We look up the called number, create a conversation linked to that location, and return the greeting, language and garage details.
4. Tools send the conversation ID. **The server derives the garage from it; the model never supplies a garage ID.**
5. The agent requests slots, reads back the choice, and books after a clear yes.
6. If the slot has just gone, the API returns alternatives instead of an error.
7. The post-call webhook stores the transcript, outcome and duration. It is deduplicated by conversation ID.

- **To verify:** the call-start payload is documented for Twilio calls. SIP documentation mentions the same webhook, but we must confirm that the called number and conversation ID arrive for a SIP call.
- Assume a failed or slow call-start webhook can stop the call from starting. It must stay small and fast, and the carrier should forward to a garage phone when the agent is unavailable.
- A conversation with no post-call webhook after a configured time is fetched from the ElevenLabs API by the worker.

### Booking and message

1. One transaction writes the appointment, its resource allocations, the message record and an outbox event.
2. The worker claims the event and sends it to n8n with a short-lived signature.
3. n8n acknowledges immediately, then claims the message from FastAPI. Only then does it receive the phone number and text.
4. n8n sends the SMS and reports `sent` or `failed`.
5. The SMS provider reports final delivery **directly to FastAPI**, which avoids a second n8n execution per message.

### Reminders

The worker schedules reminders, not n8n. It checks the appointment again before sending, and FastAPI checks once more when n8n claims the message. Moved, cancelled or late reminders are refused.

### Password reset

1. A staff member requests a reset. FastAPI gives the same response whether or not the account exists.
2. For an active account, one transaction cancels earlier reset links, stores the new token's **hash**, and queues an email job containing the token in encrypted form.
3. The email worker decrypts the token in memory, sends the link through the email provider and erases the encrypted copy.
4. The link opens a dashboard page. Opening it does not use the token, so email security scanners cannot invalidate it.
5. On submission, FastAPI checks that the token is valid, unexpired and unused, then updates the password, marks the token used and ends all the user's sessions in one transaction.
6. The email worker sends a "your password was changed" notice, without a link that grants access.

| Failure | What happens |
|---|---|
| Temporary provider error or timeout | Retried with increasing delays, only while the token is valid. A duplicate email contains the same link and is harmless |
| Permanent rejection | Marked `failed`, logged and not retried |
| Token expires before delivery | Marked `expired` and the encrypted token is erased; the user requests a new link |
| Repeated failures | An administrator alert that does not depend only on email |

### Staff invitation

1. An owner or manager invites a person by email and role. FastAPI checks that they may grant that role; only an owner can invite another owner.
2. One transaction stores the invitation with the token's **hash** and queues an email job with the token encrypted.
3. The email worker sends the link and erases the encrypted copy, with the same retry and failure rules as password reset.
4. Opening the link does not use the token. On acceptance, FastAPI checks it again, then creates the membership and marks the invitation accepted in one transaction.
5. A new user sets a password. An existing user must sign in with the invited email address first.

Resending creates a new token and cancels the old one. Owners and managers can see whether the email was sent or failed, and can revoke an invitation that has not been accepted.

## Reliability

Events are delivered at least once, so duplicates are expected and must be harmless.

| Failure | What happens |
|---|---|
| n8n is down, over quota or rejects the event | The outbox retries with increasing, randomised delays, then raises an alert |
| n8n accepts the event but never claims the message | The worker sends the event again; this is safe because a message can be claimed only once |
| The claim response is lost | The same n8n execution can repeat its claim and get the same answer |
| The same event arrives twice | The second claim is refused |
| The SMS provider clearly rejects the message | Temporary errors are queued again up to a limit; permanent errors are marked `failed` |
| n8n stops after claiming, or the send times out | We cannot know whether it was sent. It becomes `needs_review` and is not resent automatically |
| The message is too late to be useful | It becomes `expired` |
| Delivery reports arrive twice or out of order | Status only moves forward |

- The SMS send step in n8n has automatic retry **off**. FastAPI alone decides on retries, which prevents duplicate messages.
- If the SMS provider supports idempotency keys, the message ID is used as the key.
- The worker limits its send rate to stay within n8n's concurrency limit.
- An n8n or ElevenLabs outage never affects bookings made in the dashboard.

## Technical decisions

| # | Decision | Why | Cost or alternative |
|---|---|---|---|
| 1 | Modular monolith | One deployment, easy debugging, transactions across modules | Module boundaries rely on discipline and tests |
| 2 | Shared tables with `organization_id` and row-level security (RLS) | Cheap to run; the database blocks leaks even if a query forgets a filter | Every transaction must set the tenant |
| 3 | Bays and technicians are both `resources` | One table and one constraint prevent every kind of overlap | Type-specific fields must stay few |
| 4 | PostgreSQL exclusion constraint for overlaps | Checking in Python alone fails when two calls book at once | Needs the `btree_gist` extension |
| 5 | Availability is calculated, not stored | Rules change without regenerating slots | Needs careful tests and indexes |
| 6 | No slot reservation during a call | Avoids abandoned holds; booking is atomic and offers alternatives | A caller occasionally loses a slot |
| 7 | Outbox and jobs in PostgreSQL | An event is saved with its booking; no Redis to operate | Revisit at high volume |
| 8 | n8n orchestrates delivery; FastAPI decides | Core behaviour stays tested and versioned, and n8n can be replaced | Some logic takes more code |
| 9 | Password-reset and staff invitation emails are sent by a dedicated email worker and provider, not n8n. **Agreed 2026-12-25** | These links would let anyone reading n8n's data take over or join an account; both also keep working when n8n is down or over quota | One more small container and one more provider |
| 10 | One shared agent template, personalised at call start | One prompt to test and improve for every garage | Per-garage agents only if a garage truly needs one |
| 11 | Server-side sessions in secure cookies | Instantly revocable, not readable by scripts | Needs CSRF protection |
| 12 | SQLAlchemy 2 and Alembic | Mature, supports PostgreSQL ranges and constraints | More explicit than lighter ORMs |
| 13 | Vite, React, TypeScript, Tailwind CSS, TanStack Query | A private dashboard needs no server rendering | A marketing site would be separate |
| 14 | TypeScript client generated from OpenAPI | API mismatches fail at build time | A generation step in CI |
| 15 | Self-hosted n8n locally, n8n Cloud in production | No subscription during development; no n8n server to run in production | Versions can differ, so workflows are tested on Cloud before release |
| 16 | Events to n8n are signed as short-lived JWTs | n8n's Webhook node supports JWT natively, so no custom checking code. With a key pair, n8n holds only the public key | Behaviour on both editions must be proven in Phase 4 |
| 17 | All our services run in Docker | The same image runs locally, in staging and in production | Docker must be patched and maintained |

## Designed for other countries and businesses

| Concern | Rule |
|---|---|
| Money | Integer minor units plus an ISO 4217 currency code. KES 2,500.00 is `250000`, `KES` |
| Time | Stored in UTC; each location has an IANA timezone such as `Africa/Nairobi` |
| Phone numbers | Stored as E.164, parsed using the location's country |
| Language | BCP 47 tags such as `en-KE` and `sw-KE`; text in translation files and templates |
| Providers | Telephony, SMS, email, voice, automation and payments sit behind interfaces |
| Regulation | Retention and disclosure are settings, not constants |
| Business type | Scheduling uses only services, resources and time. Vehicles are optional and stay in the customers module; garage wording stays in translations and prompts |

Garages remain the only supported market. Another business type would add its own resource types, customer details and way of verifying callers, without changing scheduling.

Building tax rules, multi-currency reporting or a generic business-type system now would be guesswork, so they are left out.
