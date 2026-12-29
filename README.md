# SalesPilot AI

An AI receptionist and booking system, by phone or browser, for an automotive garage in Kenya. The MVP serves one garage; more can be added later.

**The goal:** a garage never loses a booking because nobody answered the phone.

> **Status: Phase 0, design under review.** This repository contains design documents and an empty folder structure. There is no application code yet, so there is nothing to install or run.

## What the MVP will do

- **Give customers two ways to talk to the agent:** enter basic details and call from the browser, or dial the garage's number
- **Answer calls** in English: answer questions, book, reschedule, cancel, record an enquiry or hand off to a person
- **Protect bookings:** changing an earlier booking or its details needs a code sent by email. If the code does not arrive or there is no email, staff can help after verifying the customer
- **Manage appointments** in a web dashboard, with double-bookings blocked by the database
- **Notify garage staff** of new bookings, changes, cancellations and leads by push notification (Pushover), email or WhatsApp
- **Tell customers their booking status** by WhatsApp or email: received, confirmed, declined, changed or cancelled
- **Keep track** of customers, vehicles and enquiries that did not become bookings
- **Fit the garage** through its own services, prices, hours, bays, technicians and booking rules

The MVP runs for one garage without branches. Self-service signup, billing, customer reminders and marketing, SMS, outbound calls, languages other than English, calendar sync and online payments are not in the MVP. See the [full scope](docs/spec.md).

## How it will work

```
Phone or browser call --> ElevenLabs --+
Customer --> Customer app -------------+--> FastAPI --> PostgreSQL
Garage staff --> Dashboard ------------+                    |
                                                         Workers
                                                          |    |
                   Pushover, email, WhatsApp <-- n8n <----+    +--> account emails, booking codes
```

- **FastAPI** holds all business rules. The voice agent and the dashboard use the same booking logic.
- **PostgreSQL** is the only source of truth, and is ready to keep garages' data separate if more are added.
- **ElevenLabs** handles speech. It never chooses the garage, calculates slots or invents prices.
- **n8n** delivers staff notifications (Pushover, email, WhatsApp) and customer booking updates (WhatsApp, email). It has no database access, and bookings keep working if it is down.
- **Call audio is not stored.** Transcripts are kept for 90 days, subject to legal review.

| Area | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 18 |
| Dashboard | React, TypeScript, Vite, Tailwind CSS, TanStack Query |
| Customer app | Same React project, separate entry point |
| Voice | ElevenLabs Cloud, WebRTC for browser calls |
| Automation | n8n: self-hosted for local development, n8n Cloud in production |
| Notifications | Staff: Pushover, email, WhatsApp Cloud API. Customers: WhatsApp, email |
| Deployment | Docker Compose, Caddy |

## Repository layout

| Folder | Will contain |
|---|---|
| [`backend/`](backend) | API, workers, migrations and tests |
| [`frontend/`](frontend) | Staff dashboard and customer app |
| [`voice/`](voice) | Agent prompts, tool settings and scripted test calls |
| [`automation/`](automation) | Exported n8n workflows, without credentials |
| [`infra/`](infra) | Caddy, PostgreSQL and operations scripts |
| [`docs/`](docs) | Design documents |

## Roadmap

| Phase | Delivers | Status |
|---|---|---|
| 0 | Design and repository | In review |
| 1 | Docker, CI and migrations, then the garage record, data separation, login and roles | Not started |
| 2 | Garage configuration, customers, vehicles | Not started |
| 3 | Scheduling and calendar | Not started |
| 4 | Leads, staff notifications and customer booking updates | Not started |
| 5 | English voice: browser calls, then phone calls | Not started |
| 6 | n8n Cloud, production hardening, legal review and pilot | Not started |

Phone calls in Phase 5 are built and tested on any phone number ElevenLabs supports. The number a real garage will use is chosen before the Phase 6 pilot.

## Documentation

Start with the [intent](docs/intent.md) and [current status](docs/status.md).

- **Product:** [intent](docs/intent.md), [specification](docs/spec.md), [roadmap](docs/roadmap.md)
- **Design:** [tech stack](docs/tech-stack.md), [architecture](docs/architecture.md), [data model](docs/data-model.md), [API contracts](docs/api-contracts.md), [project structure](docs/project-structure.md), [security, privacy and deployment](docs/security-privacy-deployment.md)
- **Progress:** [decisions](docs/decisions.md), [tasks](docs/tasks.md), [status](docs/status.md)

## Ground rules

- Never commit secrets, customer data or call recordings.
- Use invented data outside production.
- Check n8n workflow exports for secrets before committing them.

Setup instructions will be added in Phase 1.
