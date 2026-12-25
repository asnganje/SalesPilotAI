# SalesPilot AI: Phase 0 design

Status: **draft for review** (updated 2026-12-25). The Git repository is initialised. No application code or Docker files are created until this is approved.

| Document | Covers |
|---|---|
| [01-mvp-scope.md](01-mvp-scope.md) | What the first version does and does not do, and the phases |
| [02-architecture.md](02-architecture.md) | Components, environments, key flows, reliability, technical decisions |
| [03-data-model.md](03-data-model.md) | Entities, relationships, constraints |
| [04-api-boundaries.md](04-api-boundaries.md) | API surfaces, endpoints, authentication, events |
| [05-folder-structure.md](05-folder-structure.md) | Repository layout and module rules |
| [06-licensing-security-deployment.md](06-licensing-security-deployment.md) | Licences, n8n editions, data protection, security, hosting, costs |

## Agreed

**Product**

- Automotive garages first, without blocking other appointment-based businesses later.
- Kenya first, KES first. Other countries, currencies and languages must be possible without redesign.
- Inbound calls only.
- English dashboard and voice. Swahili only after it passes real call tests.
- Call audio is not stored. Transcripts are kept for 90 days, subject to legal review.
- SMS first. WhatsApp after the MVP.
- Bookings are confirmed automatically by default, with a per-location "staff must approve" setting.
- SalesPilot is the system of record for appointments. No calendar sync in the MVP.
- No pilot garage yet, so services, hours, durations and booking rules are configuration, not code.

**Technology**

- FastAPI holds all business logic. PostgreSQL is the only source of truth. React and Tailwind CSS for the dashboard.
- Local development uses the existing self-hosted n8n; production uses n8n Cloud. Switching is a configuration change.
- ElevenLabs Cloud in every environment, connected directly to FastAPI.
- All our own services run in Docker.
- SalesPilot's database is separate from n8n's.
- Password-reset and staff invitation emails are sent by our own email worker through an email provider, never through n8n. FastAPI owns both processes. n8n handles business workflows, SMS and appointment messages.

## Open decisions

| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| 1 | n8n for staging | A separate self-hosted container on the staging server, plus a test on n8n Cloud with invented data before each production release | Phase 4 |
| 2 | Production host and region | One Ubuntu server; choose the region after measuring delay from Kenya | Phase 6 |
| 3 | Kenyan telephony provider | None yet; depends on the investigation below | Phase 5 |
| 4 | SMS provider | Compare Kenyan providers on delivery reports, sandbox, price and sender ID | Phase 4 |
| 5 | Email delivery provider | Compare delivery to Kenyan inboxes, data processing terms, location and price. Local development uses a simulator | Before staging sends real email |
| 6 | Development tunnel for ElevenLabs | Choose one with a stable address and path restrictions | Phase 5 |

## To prove

**Before Phase 4 is complete (n8n)**

1. n8n accepts our signed events, and rejects expired or altered ones, on self-hosted and Cloud.
2. One workflow export runs on both, changing only configuration and credentials.
3. Execution data is not saved for successful, failed or manual runs.

**Before Phase 5 (voice)**

1. A Kenyan number can reach ElevenLabs over SIP using TCP or TLS.
2. The called number and conversation ID reach our call-start webhook on a SIP call.
3. A call can be transferred to a garage's Kenyan mobile number.
4. The response delay is acceptable from Kenya.
5. English is understood well enough on real Kenyan phone calls.
6. The cost per call minute supports the price garages will pay.

Swahili is evaluated after English passes and does not block Phase 5.

**Before a real garage goes live**

1. n8n confirms in writing that a Cloud account may support a multi-garage product.
2. A Kenyan lawyer reviews every item marked **[LAWYER]** in document 06.
3. Data processing agreements and a data protection impact assessment are complete.
