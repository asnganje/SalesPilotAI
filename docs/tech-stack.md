# Tech stack

| Area | Choice | Why |
|---|---|---|
| Backend | Python, FastAPI | Holds all business rules |
| Data access | SQLAlchemy 2, Alembic | Supports PostgreSQL ranges and constraints |
| Database | PostgreSQL 18 | Overlap constraints prevent double-booking; row-level security keeps it ready for more garages; also runs the job queue |
| Dashboard | React, TypeScript, Vite | Private app, no server rendering needed |
| Styling and data | Tailwind CSS, TanStack Query | Fast to build |
| API client | Generated from OpenAPI | Mismatches fail at build time |
| Customer app | Same React project, separate entry point | Shares components; dashboard code is not sent to customers |
| Voice | ElevenLabs Cloud; React SDK over WebRTC for browser calls | Speech and conversation on both channels |
| Automation | n8n: self-hosted locally, Cloud in production | No subscription during development |
| Notifications | Pushover (staff only), email, WhatsApp Cloud API | Sent by n8n to staff, and to customers who agree. Pushover is built first because it is simplest |
| Email provider | To be chosen | Account emails, booking change codes and system alerts from our worker; staff notifications and customer updates from n8n |
| Deployment | Docker Compose, Caddy, Ubuntu LTS | One server is enough for one garage |

Not used: Redis or a message broker. PostgreSQL handles jobs at this scale.

## Cost notes

Seen on 2026-12-25; recheck before subscribing.

| Service | Production starting point |
|---|---|
| n8n Cloud | Starter €20/month billed annually, 2,500 executions; each notification uses at least one, so every extra channel adds to the total |
| ElevenLabs | Creator $22/month, 275 minutes; extra minutes $0.08 plus model costs, and telephony costs for phone calls; browser calls use the same minutes |
| Pushover | To check: app licence per staff device and monthly message limit |
| WhatsApp Cloud API | To check: price per template message in Kenya |
| Server, email, pilot phone number | To be quoted |
