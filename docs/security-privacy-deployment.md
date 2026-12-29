# Security, privacy and deployment

Engineering notes, not legal advice. **[LAWYER]** items need a Kenyan data protection lawyer before a real garage goes live. The detailed research and sources are in git history: `git show f50a3ec:docs/06-licensing-security-deployment.md`.

## Security

| Risk | Control |
|---|---|
| Data mixes if more garages are added later | Row-level security and composite foreign keys from the start, tested with an invented second garage |
| Stolen passwords | Argon2id, rate limits, revocable sessions |
| Leaked reset or invitation link | Hashed, single-use, expiring tokens |
| Forged or repeated webhooks | Signatures or secrets, deduplication |
| Caller manipulates the agent | Narrow tools; the server enforces every rule |
| Caller impersonates a customer | Matching details only find a booking. Seeing or changing it needs a code sent to the email already saved with it, or staff who have verified the customer |
| Someone guesses or steals a booking code | 6 digits, hashed, single-use, 10 minutes, 5 attempts, tied to one booking and one call; sending is limited; only staff can change the email address |
| Someone tricks staff into a change | Staff call the number already on the booking or check in person, even when the customer reports an email problem; otherwise the booking stays unchanged. The dashboard requires the check to be recorded, and the audit log keeps it |
| n8n is compromised | No database access; its token can only claim and report notifications. Its email and WhatsApp credentials are used for nothing else |
| Call flooding | Call length, concurrency and usage limits, in total and per browser and IP address. IP limits are generous, because many mobile customers share one address. Browser calls have their own daily limit, so they cannot use up the minutes for phone calls |
| Browser calls are open to anyone, including bots | Private agent; the API key stays on the server; tokens are short-lived and issued only after the origin and limit checks; a bot check can be added ([open decision 8](decisions.md)) |
| Fake bookings fill the calendar | Limits on browser bookings per call, browser and phone number; bookings are marked by channel; the garage can require approval |
| Someone gives another person's number | Details are marked unverified and never linked to an existing customer; updates per number are limited and STOP works |
| Customer sees another customer's data | No booking list or search for customers; the page reads only the call in its cookie; tests cover this |
| Leaked secrets | Never in Git, images or workflow exports; different in each environment |

## Privacy

- The agent discloses that it is an AI and that the call is transcribed. **[LAWYER]** Confirm wording and consent.
- The customer app shows the same notice on the details form, before each browser call starts, and says what the details are used for, including that the email address receives booking change codes.
- Staff notifications, on every channel, contain only what staff need: customer name, service and time. No phone numbers or transcripts; staff open the dashboard for details.
- WhatsApp notifications go only to staff who have opted in, and stop when they opt out.
- Customers get updates only after agreeing on the call or with staff. STOP ends WhatsApp updates; staff can turn off either channel on request. **[LAWYER]** Confirm consent wording and whether verbal consent is enough.
- Customer updates contain only the garage's name and phone number, service, date, time and status, in case the number or address is wrong. No vehicle registration, price or transcript. Code emails contain only the garage's name, the code, its expiry time and advice to ignore the email if they did not ask for it.
- ElevenLabs, n8n Cloud, Pushover, Meta (WhatsApp), email and hosting providers may process data outside Kenya. **[LAWYER]** Confirm the legal basis and agreements for each.
- Check whether SalesPilot and the garage must register with the regulator (ODPC). **[LAWYER]**

| Data | Kept for (subject to review) |
|---|---|
| Call audio | Not stored |
| Transcripts, including at ElevenLabs | 90 days |
| Details typed before a browser call that led to no booking or enquiry | 90 days, with the transcript |
| Booking change codes (hashed) | Deleted within 24 hours |
| Browser call cookies, and IP addresses used for limits | Deleted within 24 hours |
| n8n execution data | Not saved |
| Notifications | 90 days |
| WhatsApp opt-outs (hashed numbers) | Until the person opts in again |
| Audit log | 24 months |
| Backups | 30 days |
| Customers and appointments | While the garage is a client |

## Deployment

| | Local | Staging | Production |
|---|---|---|---|
| Our services | Docker Compose | Docker Compose | Docker Compose on one Ubuntu server |
| n8n | Existing self-hosted | To decide | n8n Cloud |
| ElevenLabs | Development agent | Staging agent | Production agent |
| Pushover | Test application | Test application | Production application |
| Email | Simulator | Approved test addresses | Live |
| WhatsApp | Meta test number | Meta test number, approved recipients | Garage's business number |
| Data | Invented | Invented | Real |

- **Containers:** API, worker, account message worker, PostgreSQL and a one-off migration; Caddy in production.
- Only ports 80 and 443 are public, plus restricted key-only SSH.
- Moving between self-hosted n8n and Cloud changes configuration and credentials only.
- Workflows use built-in nodes and are checked for secrets before being committed.

## Operations

- Encrypted off-site backups. Targets: lose at most 15 minutes, recover within 4 hours. Test a restore before the pilot.
- Alert at 70%, 85% and 95% of n8n, ElevenLabs, Pushover, email and WhatsApp limits.
- System alerts are sent by the account message worker, so they do not depend on n8n.
