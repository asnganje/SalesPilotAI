# SalesPilot AI

An AI phone receptionist and booking system for automotive garages, starting in Kenya.

**The goal:** a garage never loses a booking because nobody answered the phone.

> **Status: Phase 0, design under review.** This repository contains design documents and an empty folder structure. There is no application code yet, so there is nothing to install or run.

## What the MVP will do

- **Answer inbound calls** in English: answer questions, book, reschedule, cancel, take a message or hand off to a person
- **Manage appointments** in a web dashboard, with double-bookings blocked by the database
- **Send SMS** confirmations, changes, cancellations and reminders
- **Keep track** of customers, vehicles and enquiries that did not become bookings
- **Fit each garage** through its own services, prices, hours, bays, technicians and booking rules

Outbound calls, WhatsApp, Swahili voice, calendar sync and online payments are not in the MVP. See the [full scope](docs/01-mvp-scope.md).

## How it will work

```
Caller --> ElevenLabs (voice) --+
                                +--> FastAPI --> PostgreSQL
Garage staff --> Dashboard -----+                    |
                                                  Workers
                                                   |    |
                                      n8n --> SMS -+    +--> account emails
```

- **FastAPI** holds all business rules. The voice agent and the dashboard use the same booking logic.
- **PostgreSQL** is the only source of truth, and keeps each garage's data separate.
- **ElevenLabs** handles speech. It never chooses the garage, calculates slots or invents prices.
- **n8n** delivers appointment messages. It has no database access, and bookings keep working if it is down.
- **Call audio is not stored.** Transcripts are kept for 90 days, subject to legal review.

| Area | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 18 |
| Dashboard | React, TypeScript, Vite, Tailwind CSS, TanStack Query |
| Voice | ElevenLabs Cloud |
| Automation | n8n: self-hosted for local development, n8n Cloud in production |
| Deployment | Docker Compose, Caddy |

## Repository layout

| Folder | Will contain |
|---|---|
| [`backend/`](backend) | API, workers, migrations and tests |
| [`frontend/`](frontend) | Staff dashboard |
| [`voice/`](voice) | Agent prompts, tool settings and scripted test calls |
| [`automation/`](automation) | Exported n8n workflows, without credentials |
| [`infra/`](infra) | Caddy, PostgreSQL and operations scripts |
| [`docs/`](docs) | Design documents |

## Roadmap

| Phase | Delivers | Status |
|---|---|---|
| 0 | Design and repository | In review |
| 1 | Docker, CI and migrations, then tenancy, login and roles | Not started |
| 2 | Garage configuration, customers, vehicles | Not started |
| 3 | Scheduling and calendar | Not started |
| 4 | Leads and SMS through n8n | Not started |
| 5 | English voice, then Swahili evaluation | Not started |
| 6 | n8n Cloud, production hardening, legal review and pilot | Not started |
| 7 | Self-service signup, billing, M-Pesa | Not started |

Phase 5 depends on finding a Kenyan phone provider that works with ElevenLabs. None is confirmed yet.

## Documentation

Start with the [design overview](docs/README.md), which lists agreed decisions, open decisions and what still has to be proven.

1. [MVP scope and phases](docs/01-mvp-scope.md)
2. [Architecture](docs/02-architecture.md)
3. [Data model](docs/03-data-model.md)
4. [API boundaries](docs/04-api-boundaries.md)
5. [Folder structure](docs/05-folder-structure.md)
6. [Licensing, security and deployment](docs/06-licensing-security-deployment.md)

## Ground rules

- Never commit secrets, customer data or call recordings.
- Use invented data outside production.
- Check n8n workflow exports for secrets before committing them.

Setup instructions will be added in Phase 1.
