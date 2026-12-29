# Project structure

```
SalesPilotAI/
├── backend/
│   ├── app/
│   │   ├── core/            config, database, data separation, security, outbox, jobs
│   │   ├── modules/         auth, organizations, catalog, customers, scheduling,
│   │   │                    leads, conversations, notifications, analytics
│   │   └── integrations/    elevenlabs, n8n, email (Phase 1), whatsapp (Phase 4)
│   ├── migrations/
│   └── tests/               unit, integration
├── frontend/src/
│   ├── app/                 routing, providers, layout
│   ├── customer/            customer app: details form, browser call, booking code, booking summary; no login (Phase 5)
│   ├── features/            one folder per product area
│   ├── components/          shared UI
│   ├── api/                 generated client
│   └── locales/             translations
├── automation/n8n/workflows/   exported workflows, without credentials
├── voice/                   prompts, tools, scenarios
├── infra/                   caddy, postgres, scripts
└── docs/
```

## Rules

- The MVP serves one garage. The `organizations` module holds its settings; there are no signup, billing or garage-switching modules.
- Code is grouped by feature. Modules use `router.py`, `schemas.py`, `models.py` and `service.py` as needed.
- Routers handle HTTP; services hold business rules.
- Modules call each other's services, never their tables.
- `integrations/` translates provider formats only.
- Pushover, notification emails and WhatsApp are sent from the n8n workflow, so they have no backend adapter. `integrations/email` is for account emails, booking change codes and system alerts only; `integrations/whatsapp` only receives Meta's webhooks.
- The existing local n8n installation is separate and not managed here.

## Added later

| Files | Phase |
|---|---|
| Dockerfiles, `compose.yaml`, `compose.local.yaml`, `.env.example`, `pyproject.toml`, `package.json` | 1 |
| `compose.n8n-local.yaml` | 4 |
| `compose.production.yaml` | 6 |
