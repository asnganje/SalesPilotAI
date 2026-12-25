# Folder structure

```
SalesPilotAI/
├── backend/
│   ├── app/
│   │   ├── core/               config, database, tenancy, security, errors, outbox, jobs
│   │   ├── modules/
│   │   │   ├── auth/           login, sessions, password reset
│   │   │   ├── organizations/  organizations, locations, members
│   │   │   ├── catalog/        services and prices
│   │   │   ├── customers/      customers, vehicles, consents
│   │   │   ├── scheduling/     hours, resources, availability, appointments
│   │   │   ├── leads/
│   │   │   ├── conversations/  calls and transcripts
│   │   │   ├── notifications/  templates, messages, reminders
│   │   │   └── analytics/      summaries and usage
│   │   └── integrations/
│   │       ├── elevenlabs/     voice provider adapter
│   │       ├── n8n/            automation adapter, same for self-hosted and Cloud
│   │       ├── email/          email provider adapter (Phase 1)
│   │       └── sms/            delivery reports (Phase 4)
│   ├── migrations/
│   └── tests/                  unit, integration
├── frontend/
│   └── src/
│       ├── app/                routing, providers, layout
│       ├── features/           one folder per product area
│       ├── components/         shared UI
│       ├── api/                generated client
│       └── locales/            translations
├── automation/n8n/
│   ├── workflows/              exported workflows, without credentials
│   └── README.md               credential names, n8n versions, import steps (Phase 4)
├── voice/
│   ├── prompts/
│   ├── tools/                  tool and agent settings, without secrets
│   └── scenarios/              scripted test calls
├── infra/
│   ├── caddy/
│   ├── postgres/               roles and extensions
│   └── scripts/                deploy, backup, restore, workflow export and import
└── docs/
```

Each backend module uses the same files as needed: `router.py`, `schemas.py`, `models.py`, `service.py`.

- **Grouped by feature, not file type**, so a change to scheduling stays in one place.
- **One repository**, so an API change and its dashboard change ship together.
- **Prompts and workflows are versioned**, because they change behaviour as much as code does. Exports are checked for secrets before being committed.
- **The existing n8n installation is not in this repository.** SalesPilot only connects to its Docker network.
- `billing/` and `integrations/payments/` are added in Phase 7, not before.

## Files added later

Outside `docs/`, only `.gitignore` and directories with `.gitkeep` placeholders exist now. None of the files below have been created.

| File | Purpose | Phase |
|---|---|---|
| `.dockerignore` | Keep secrets and build files out of images | 1 |
| `backend/Dockerfile` | One image for the API, workers and migrations | 1 |
| `frontend/Dockerfile` | Development server, and built files for Caddy | 1 |
| `compose.yaml` | Services shared by all environments | 1 |
| `compose.local.yaml` | Local ports, live reload, frontend server | 1 |
| `compose.n8n-local.yaml` | Joins the existing n8n Docker network, whose name is a setting. Optional, so SalesPilot also starts without n8n | 4 |
| `compose.production.yaml` | Caddy, restart rules, backups | 6 |
| `.env.example` | Every setting with safe example values | 1 |
| `pyproject.toml`, `package.json` | Dependencies | 1 |
