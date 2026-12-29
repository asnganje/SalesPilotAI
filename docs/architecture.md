# Architecture

```
Caller ----> phone number -----+
                               +--> ElevenLabs --+
Customer --> browser (WebRTC) -+                 |
Customer --> Customer app (via Caddy) -----------+--> FastAPI --> PostgreSQL
Garage staff --> Dashboard (via Caddy) ----------+                    |
                                                                   Workers
                                                                   |     |
         people <-- Pushover, email, WhatsApp <-- n8n <------------+     +--> account emails
```

## Responsibilities

| Component | Owns | Must not |
|---|---|---|
| FastAPI | Business rules, permissions, data separation, all writes | Do long work inside a request |
| Worker | Outbox delivery, retries, quota alerts, data clean-up | Have different rules from the API |
| Account message worker | Staff invitation, password-reset and login-related emails, booking change codes, system alerts | Send appointment notifications |
| PostgreSQL | The only source of truth | Be public or shared with n8n |
| n8n | Delivering staff notifications and customer booking updates | Access the database or decide business rules |
| ElevenLabs | Speech and conversation | Choose the garage, calculate slots, invent prices |
| Dashboard, customer app | Presentation | Be trusted for authorization, or hold the ElevenLabs API key |

ElevenLabs calls FastAPI directly, never through n8n, to keep live calls fast.

## One garage now, more later

The MVP serves one garage, created by a setup command. There is no signup, billing, garage switching or garage name in web addresses. Tables still carry `organization_id` with row-level security, so more garages can be added later without rebuilding the database.

## Key flows

**Phone call**

1. ElevenLabs sends the called number and conversation ID to FastAPI.
2. FastAPI checks that the number belongs to the garage and returns the greeting and its details.
3. The agent uses tools to find slots and book. The server derives the garage from the conversation ID.
4. If a slot has just gone, the API returns alternatives.
5. After the call, a webhook stores the transcript, outcome and duration.

**Browser call**

1. The customer opens the garage's page, enters a name, phone number, and optional email address and vehicle registration, and presses **Talk to us**. There is no login.
2. The page asks FastAPI to start a call. FastAPI checks the details and call limits, then requests a short-lived WebRTC token from ElevenLabs.
3. ElevenLabs returns the token with a conversation ID. FastAPI saves that ID with the garage and the details before giving the token to the browser, and sets a short-lived cookie tied to this call only.
4. The browser connects its microphone directly to ElevenLabs. Audio does not pass through our server.
5. Tools, booking and the post-call webhook work as for a phone call. The server takes the garage and the customer's details from the saved conversation. The agent can correct the details if the caller asks. They are treated as unverified.
6. The page uses the cookie to show what was booked on this call, including the booking reference.
7. ElevenLabs can transfer phone calls only. If the customer wants a person, the agent records a callback request and the page shows the garage's number.

**Changing an earlier booking**

1. The caller asks for a change. The agent sends the vehicle registration, plus the booking reference on a browser call, to FastAPI.
2. If they match a booking that has an email address, FastAPI saves a hashed code and the account message worker emails it. The agent gets the same answer either way.
3. The customer types the code on the page, or reads it to the agent on a phone call. FastAPI checks it and marks that booking as verified for that call.
4. The agent's tools can now read and change that booking. FastAPI checks this on every request.
5. If there is no email address, the code does not arrive or it is not accepted, the customer calls the garage and is transferred to staff, or the agent records a callback request. Staff verify the customer first, then make the change in the dashboard.

**Booking and notification**

1. One transaction saves the appointment, one notification record per staff recipient and channel, one for the customer if they agreed to updates, and the outbox events.
2. The worker sends a signed event containing only IDs to n8n.
3. n8n claims the notification from FastAPI to get its channel, text and recipient.
4. n8n switches on the channel, sends the message and reports the result.
5. Meta reports WhatsApp delivery failures and STOP replies directly to FastAPI, not through n8n. This avoids using an n8n execution for every status event.
6. If the customer's message fails or expires, and they did not already hear the news on a call, the appointment is marked **Call customer**.

When a booking changes again before an update is sent, FastAPI refuses the claim for the outdated message, so customers do not get old news.

**Account emails**

FastAPI creates a single-use token and queues the message. The account message worker sends staff links by email, directly to the provider. They never pass through n8n. Booking change codes use the same worker, but are 6-digit codes, not links.

**Which path a message takes**

| Message | Channel | Sent by |
|---|---|---|
| Garage staff account emails: invitations, password resets and login-related messages | Email | Account message worker, never n8n |
| Customer booking change codes | Email | Account message worker, never n8n |
| Customer booking notifications | WhatsApp or email | Notification workflow (n8n) |
| Staff booking and lead notifications | Pushover, email or WhatsApp | Notification workflow (n8n) |

Password reset, staff authentication and booking code messages must stay outside n8n.

## Reliability

| Failure | Result |
|---|---|
| n8n is down | The booking is safe; notifications retry until they expire |
| One channel is down | Only that channel's notifications retry; the others are not resent |
| Duplicate event | The second claim is refused |
| Unknown send result | Retried; a rare duplicate message is acceptable |
| ElevenLabs or our server is down | The carrier forwards phone calls to a garage phone; the customer app shows the garage's number if it can still load |
| Code email is late or not delivered | The booking is unchanged; the customer can ask for a new code, or call staff, who verify them before changing it |
| Browser call drops | Completed bookings are safe; the customer can call again by browser or phone |

The dashboard always shows new bookings and leads, so a missed staff notification loses nothing. A customer who has not been told of a change shows as **Call customer**.
