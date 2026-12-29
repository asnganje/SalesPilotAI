# Decisions

## Agreed

| # | Decision | Why |
|---|---|---|
| 1 | Garages in Kenya first, inbound calls only | Focus |
| 2 | FastAPI holds all business rules; PostgreSQL is the only source of truth | One place to test and trust |
| 3 | Modular monolith | Simple to deploy and debug |
| 4 | Shared tables with row-level security | Cheap, and the database blocks leaks. The MVP has one garage; this keeps the database ready for more (27) |
| 5 | Database constraint prevents double-booking | Safe when two calls book at once |
| 6 | Outbox and jobs in PostgreSQL | No Redis to operate |
| 7 | ElevenLabs connects directly to FastAPI | Less delay, fewer failure points |
| 8 | Self-hosted n8n locally, n8n Cloud in production | No subscription during development |
| 9 | Account emails use our own worker, not n8n | Links are sensitive and must work without n8n |
| 10 | No audio storage; transcripts kept 90 days | Privacy; subject to legal review |
| 11 | English first; Swahili after real call tests | Quality; replaced by 19 |
| 12 | Bookings confirm automatically by default | Staff approval is a per-garage setting |
| 13 | **2026-12-28:** no SMS or messaging service in the MVP; Pushover push notifications instead | Simpler and cheaper; replaces the earlier "SMS first" decision |
| 14 | **2026-12-28:** n8n stays in the MVP and delivers the Pushover notifications | Confirmed by the project owner |
| 15 | **2026-12-28:** staff notifications also go by email and WhatsApp through n8n, built after Pushover | Staff choice and n8n practice; amends 13 and extends 14. SMS and customer messaging stay out of the MVP |
| 16 | **2026-12-28:** customers who agree get booking status updates by WhatsApp or email through n8n | They must know whether a booking is confirmed, declined or changed; replaces the customer messaging limit in 13 and 15 |
| 17 | **2026-12-28:** Meta's WhatsApp webhooks go directly to FastAPI | Needed for failures and STOP; saves n8n executions and keeps n8n's access narrow |
| 18 | **2026-12-29:** each garage is a single independent entity; no branches or `locations` table | Simpler MVP; adding branches later will need a data migration |
| 19 | **2026-12-29:** English only in the MVP; no Swahili evaluation | Focus; replaces 11 |
| 20 | **2026-12-29:** Phase 5 does not depend on a Kenyan phone provider | Voice can be built and tested on any number ElevenLabs supports |
| 21 | **2026-12-29:** customers can reach the agent in two ways: log in and call from the browser, or phone the garage's number | Customer choice; browser calls need no phone provider. Same agent and booking rules for both. Login part replaced by 24 |
| 22 | **2026-12-29:** browser calls use ElevenLabs WebRTC, with tokens issued by FastAPI | Audio goes straight to ElevenLabs, and the server controls who can call |
| 23 | **2026-12-29:** customer login codes go by email, or by WhatsApp when the customer has no email or prefers it | Customers without email can still log in. Our own worker sends both, not n8n, because codes are sensitive; extends 9. Replaced by 24 |
| 24 | **2026-12-29:** customers never register or log in; in the browser they enter basic details and call, or they phone the garage directly | Reaching the garage must take little effort, and a typed phone number is more reliable than a spoken one. Call limits replace the login as protection, and a booking reference plus vehicle registration replaces it for changes (changes now follow 25). Customers lose the list of their own bookings. Replaces 23 and the login part of 21 |
| 25 | **2026-12-29:** changing an earlier booking or its customer details needs a code sent to the email already on the booking, or help from staff | A reference, registration or caller ID can be known or faked by someone else. Our own worker sends codes, not n8n; extends 9. The browser form gains an optional email address; customers without one go through staff. Replaces the rule for changes in 24 |
| 26 | **2026-12-29:** if the code does not arrive or email is not working, the customer can call staff, who must verify them before changing the booking | Customers are not stuck when email fails, and the staff route is not a way around the check. Staff call back the number on the booking or check in person, and record which; extends 25 |
| 27 | **2026-12-29:** the MVP serves one garage; signup, billing, M-Pesa, garage switching and garage page addresses move out of scope, and Phase 7 is removed | Focus on making one garage work well. `organization_id` and row-level security stay, so adding garages later needs no major rebuild; extends 18 |

**Effect of 13, 15 and 16:** SMS, reminders and marketing stay out of the MVP. Customers who decline updates are phoned by staff.

## Open

| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| 1 | n8n for staging | Separate self-hosted container, plus a Cloud test before release | Phase 4 |
| 2 | Phone number for the garage | Any number that customers can call affordably, that works with ElevenLabs and can forward to a garage phone | Phase 6 |
| 3 | Development tunnel for Meta and ElevenLabs webhooks | Stable address with path restrictions | Phase 4 |
| 4 | Email provider, for account emails, booking change codes, staff notifications and customer updates | Compare delivery, data terms and price; use separate credentials for n8n | Before staging sends email |
| 5 | Production host and region | One Ubuntu server; measure delay from Kenya | Phase 6 |
| 6 | WhatsApp sender | The garage's own business number; Meta's test number during development | Before staging sends WhatsApp |
| 7 | Wording of customer WhatsApp templates | Short English utility templates for updates | Before template approval |
| 8 | Bot check before a browser call | Start with call limits only; add an invisible check if they are not enough | Phase 6 |
