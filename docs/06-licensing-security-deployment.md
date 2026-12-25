# Licensing, security and deployment

Checked on 2026-12-25. This is engineering research, not legal advice. **[LAWYER]** marks conclusions a Kenyan data protection lawyer must confirm before a real garage goes live.

## Licensing

### n8n

| Environment | Terms that apply | Position |
|---|---|---|
| Local and any self-hosted staging | Community edition, Sustainable Use License | Development use fits the published guidance |
| Production | n8n Cloud subscription terms | **Not verified:** we could not open the Cloud terms. Get written confirmation that one account may support a product serving many garages |

The [licence FAQ](https://docs.n8n.io/n8n-community-license/community-license/license-faq.md) allows n8n behind the scenes in a product, but prohibits letting users create or configure workflows, including through an AI agent. We follow these rules in every environment:

- garages never access n8n or design workflow logic
- we do not sell n8n or automation building as the product
- garages do not store their own third-party credentials in our n8n without a new licence check
- we do not depend on Enterprise features
- we recheck the terms before launch, and ask license@n8n.io if the design changes

### Other components

| Component | Licence | Note |
|---|---|---|
| FastAPI, SQLAlchemy, Alembic, React, Tailwind CSS, Vite | MIT | Keep notices |
| PostgreSQL | PostgreSQL License | Permissive |
| Caddy, Docker Engine | Apache 2.0 | Docker Desktop has separate commercial terms; Ubuntu does not need it |
| ElevenLabs | Commercial service | Commercial use starts at the Starter plan; confirm the data processing terms |

Licences in this table are from memory, not rechecked. CI will scan dependency licences from Phase 1.

## n8n: self-hosted and Cloud

### Existing local installation

Local development connects to an n8n installation that already exists and is managed separately.

| Consideration | What SalesPilot does |
|---|---|
| The n8n version may change when its image is updated | Records the version with each workflow export |
| n8n has its own database | Uses a separate database container, volume and credentials |
| The n8n editor is available only on the local machine | Its API and worker join n8n's Docker network as an external network. No change to n8n is needed |
| Service names on a shared network can clash | Names its database `salespilot-db` and keeps it off that network |
| Local add-ons may not exist on Cloud | Does not use them in workflows |

n8n must be running before testing n8n flows.

### Differences

| Area | Self-hosted Community | n8n Cloud | What we do |
|---|---|---|---|
| Executions | No plan quota | Monthly limit, and 5 at once on Starter | Rate limit, count and alert |
| Server commands and files | Can be enabled | Reported as unavailable | Do not use them |
| Community nodes | Can be installed | Availability unconfirmed | Built-in nodes only |
| Custom variables (`$vars`) | [Business or Enterprise](https://docs.n8n.io/build/code-in-n8n/define-custom-variables.md) | Pro or Enterprise | Use a `Config` node |
| Environment variables (`$env`) | Available, depending on settings | Unconfirmed | Do not use them |
| Git version control | Paid editions | Not on Starter or Pro | Export files to our repository |
| Execution data redaction | Reported as Enterprise only | Unconfirmed | Do not save the data at all |
| Execution history | We set it | [7 days Starter, 30 days Pro](https://docs.n8n.io/deploy/use-n8n-cloud/configure-cloud/manage-your-data.md) | Turn off saving per workflow |
| Workflow timeout | We set it | Maximum depends on plan | Keep workflows short |
| Version | We choose | Managed by n8n | Test each release on Cloud |
| Network | Private Docker network | Public internet | HTTPS and authentication everywhere |

### Workflow portability rules

1. Use built-in nodes that exist on both editions.
2. Keep URLs in the `Config` node and secrets in n8n credentials.
3. Give credentials the same names everywhere, without personal or secret information. [Exports include credential names and IDs](https://docs.n8n.io/build/manage-workflows/export-and-import.md), so exports are checked for secrets before being committed.
4. Create credentials separately in each environment. Never export them decrypted.
5. Export as JSON. n8n's newer package format is still in preview.
6. Edit locally, export, review, then import. Never edit production directly.

### Moving to Cloud

1. Confirm the terms and sign the data processing agreement.
2. Create the Cloud instance and compare its version with the local one. Do not import from a newer version into an older one.
3. Create production credentials with new secrets.
4. Import the workflows, fill in `Config` and attach credentials.
5. Turn off saved execution data and check it is off.
6. Test with invented data: normal send, duplicate, expired message, bad token and n8n outage.
7. Change FastAPI's n8n URL and signing key. To roll back, restore the previous configuration.

Execution history does not move and is not needed, because FastAPI holds message status.

## Data protection

### Who processes personal data

| Provider | Data | Location | Contract status |
|---|---|---|---|
| ElevenLabs | Voice while processing, transcript, caller number | Outside Kenya. A regional choice is [Enterprise only](https://elevenlabs.io/docs/overview/administration/data-residency.md); do not assume one on our plan | To review |
| n8n Cloud | Phone number, message text (may include name, vehicle and appointment) | [n8n states Frankfurt](https://www.n8n.cloud/legal); confirm it is contractual | Agreement and sub-processors not found; request them |
| SMS provider | Phone number, message text | To confirm | To review |
| Email provider | Staff and invitee email address, name, and reset or invitation link | To choose | To review |
| Hosting and backup providers | Everything, encrypted in backups | To choose | To review |

Turning off saved execution data reduces what n8n keeps. n8n still processes the data while sending.

### Kenyan requirements

| Topic | Finding | What we do |
|---|---|---|
| Roles **[LAWYER]** | Garages would normally be controllers of customer data and SalesPilot their processor. We control our own account data | Data processing agreement with each garage, listing our providers |
| Registration **[LAWYER]** | The [ODPC](https://www.odpc.go.ke/faqs/) exempts an entity only if it has turnover below KES 5 million **and** fewer than 10 employees. Listed purposes, including direct marketing and telecommunications, are never exempt. Certificates last 24 months | Plan to register before the pilot; ask whether garages must too |
| Transfers abroad **[LAWYER]** | [Section 48](https://www.odpc.go.ke/wp-content/uploads/2024/02/TheDataProtectionAct__No24of2019.pdf) permits transfers with proof of appropriate safeguards, or where necessary, for example for a contract with the person. The regulator's [2026 guidance](https://www.odpc.go.ke/wp-content/uploads/2026/04/Guidance-Note-on-Cross-border-Data-Transfers.pdf) says foreign cloud processing **is** a transfer | Choose and record a legal basis for each provider |
| Transfer paperwork | The guidance expects a data processing agreement, a data protection impact assessment for cloud deployments with transfers, and records of recipient, reason and data | Complete before the pilot |
| Sub-processors **[LAWYER]** | The guidance requires specific written authorisation for onward transfers, and prohibits onward transfers for the recipient's own purposes, such as product improvement | Check whether ElevenLabs and n8n terms can meet this; opt out of model training where offered |
| Sensitive data **[LAWYER]** | Section 49 requires consent and safeguards to process sensitive data abroad | Do not ask for it; tell the agent not to collect it |
| Data location **[LAWYER]** | Local storage applies to strategic state purposes. Garage bookings do not appear to be covered | Confirm |
| Breaches | [Section 43](https://www.odpc.go.ke/wp-content/uploads/2024/02/TheDataProtectionAct__No24of2019.pdf): a controller notifies the regulator within 72 hours where there is a real risk of harm; a processor tells its controller within 48 hours where reasonably practicable | Written incident plan using these limits; seek matching provider terms |
| Retention | [General Regulations 2021](https://www.odpc.go.ke/wp-content/uploads/2024/03/THE-DATA-PROTECTION-GENERAL-REGULATIONS-2021-1.pdf), reg. 19, requires a retention schedule | Automatic deletion, schedule below |
| Marketing | Regs. 15-17 require a simple opt-out | MVP sends service messages only |
| Access and erasure | Regs. 9-12 cover access, correction, portability and erasure; access within seven days | Export and erase procedures before the pilot |

### Consent and disclosure

- The agent says at the start that it is an AI and that the call is transcribed, and offers a way to reach a person. **[LAWYER]** Confirm the wording, and whether notice is enough or consent is required.
- A caller who objects is handed to a person or invited to call the garage directly.
- Consent is recorded per purpose and channel, with the wording version. Service messages and marketing are separate purposes.
- Real recordings used for language testing need the speaker's explicit written consent and are deleted after the evaluation.

### Retention

All periods are settings and remain subject to legal review **[LAWYER]**.

| Data | Period |
|---|---|
| Call audio | Not stored |
| Transcripts, in our database and ElevenLabs | 90 days |
| n8n execution data for message workflows | Not saved, whether successful, failed or manual |
| Customers, vehicles, appointments | While the garage is a client, then exported and deleted |
| Messages | 12 months |
| Audit log | 24 months |
| Password-reset tokens | Encrypted copy erased after sending, failure or expiry; hash deleted after 7 days |
| Invitations | Encrypted token erased after sending, failure or expiry; unaccepted invitations deleted 30 days after expiry |
| Email delivery log | 90 days |
| Backups | 30 days, so erased data leaves backups within that time |

- ElevenLabs keeps conversations [indefinitely by default](https://elevenlabs.io/docs/eleven-agents/customization/privacy/retention.md). Set its retention to 90 days, disable audio saving and audio webhooks, and check both before the first real call.
- Erasing a customer deletes their transcripts in ElevenLabs as well as in our database.

### Access

| Data | Who |
|---|---|
| Transcripts | Garage owner, manager and advisor, for their own garage only |
| ElevenLabs and n8n Cloud accounts | Named SalesPilot administrators, with two-factor login where offered; no shared logins |
| Production database | Named administrators through SSH; access is logged |
| Support access to a garage's data | Platform administrators only, with a recorded reason |

## Security

### Service-to-service authentication

| Connection | Method |
|---|---|
| FastAPI → n8n | JWT signed with our private key, valid for a few minutes. n8n holds the public key |
| n8n → FastAPI | Random bearer token limited to claiming and reporting messages. We store only its hash |
| ElevenLabs → FastAPI, call start and tools | Secret header stored in ElevenLabs' secrets manager |
| ElevenLabs → FastAPI, post-call | Signature in the `ElevenLabs-Signature` header, with timestamp check |
| FastAPI → ElevenLabs | API key with the narrowest permissions offered, on the server only |
| Email worker → email provider | API key limited to sending, available only to the email worker |
| SMS provider → FastAPI | Provider signature if available; otherwise a secret URL, and the message must match one we sent |

- Every credential is different in each environment, so a development secret cannot work in production.
- Two values are accepted during rotation, so changing one causes no downtime. Rotate every 90 days, when staff leave, and after any suspected leak.
- **IP addresses:** n8n Cloud addresses are [shared and can change without notice](https://docs.n8n.io/deploy/use-n8n-cloud/configure-cloud/find-your-ip-addresses.md), so they are never proof of identity. ElevenLabs webhook addresses are [static](https://elevenlabs.io/docs/eleven-api/resources/ip-allowlisting.md) and may be used as an extra layer.

### Risks and controls

| Risk | Control |
|---|---|
| One garage sees another's data | RLS, composite foreign keys, tests on every tenant table |
| Stolen passwords | Argon2id hashing, rate limits, session revocation; two-factor login for platform admins before the pilot |
| Password-reset abuse | Hashed, single-use, short-lived tokens; identical responses; rate limits; sessions ended after a reset |
| Invitation misused or sent to the wrong person | Hashed, single-use, expiring tokens; tied to the invited email; revocable; role limits checked by FastAPI; audit log |
| Reset or invitation link exposed by the email provider | Click tracking off so links are not rewritten, short expiry, message content storage off where offered |
| Forged or repeated webhooks | Signature or secret, timestamp check, deduplication |
| Caller manipulates the agent | The agent has only narrow tools, and the server enforces every rule |
| Caller impersonates a customer | Registration check as well as caller ID |
| Call flooding runs up cost | Maximum call length, concurrency limit, per-garage usage alerts |
| n8n account or token is compromised | No database access; the token can claim only messages waiting to be sent; claims are rate limited and logged; revoke the token |
| SMS key stolen from n8n | Separate production key, provider spending limit, rotation |
| Development tunnel exposes the laptop | Expose voice routes only, use invented data, stop it when unused |
| Secrets leak | Never in Git, images or workflow exports; scanned in CI |
| Personal data in logs | Structured logs with IDs; phone numbers and transcripts redacted |
| Vulnerable dependencies | Locked versions, automated scanning, pinned images |

## Telephony and voice

**Telephony is an open technical investigation.** No Kenyan provider is confirmed as compatible, and Phase 5 cannot start until one is.

[ElevenLabs SIP requirements](https://elevenlabs.io/docs/eleven-agents/phone-numbers/sip-trunking): TCP or TLS, and G.711 or G.722 audio. UDP is experimental and Enterprise only. TLS with encrypted media is recommended.

- Africa's Talking documents forwarding calls to its own SIP accounts, but we could not confirm forwarding to an outside SIP address.
- **Ask each provider:** SIP over TCP/TLS to an external address, codecs, number type and price, business documents required, simultaneous calls, call forwarding on failure, SIP REFER transfers, and whether it needs fixed IP addresses. ElevenLabs offers fixed SIP addresses only on Enterprise.
- **Fallback:** run a small SIP gateway between the carrier and ElevenLabs. It works around protocol gaps but is another critical service, so it is not planned unless needed.
- **SMS:** a branded sender ID needs registration through a provider, per network. Start this early.

### Language testing

1. **English:** scripted browser calls, then real Kenyan phone calls with varied accents, networks and background noise. It must meet the 90% success criterion.
2. **Swahili:** only after English passes. Use real Kenyan phone calls, including mixed Swahili and English, names, registrations, dates and times.
3. Offer Swahili only if it meets the same criterion. Otherwise it stays off.

## Deployment

### Environments

| | Local | Staging | Production |
|---|---|---|---|
| Our services | Docker Compose | Docker Compose, small server | Docker Compose, Ubuntu LTS server |
| Database | Container with a named volume | Container, separate data | Container with volume, WAL archiving and backups |
| n8n | Existing self-hosted installation | **To decide**, see README | n8n Cloud |
| ElevenLabs | Cloud, development agent | Cloud, staging agent | Cloud, production agent |
| Incoming webhooks | Tunnel | Public HTTPS | Public HTTPS |
| SMS | Sandbox or simulator | Sandbox and approved test numbers | Live |
| Email | Simulator, nothing leaves the machine | Approved test addresses only | Live, from our verified domain with SPF, DKIM and DMARC |
| Data | Invented | Invented | Real |
| Usage alerts | Development budget | Development budget | Full |

Development and production use separate ElevenLabs agents and keys. A separate workspace for production is preferred; check whether that needs a second subscription. Development calls use paid minutes, so automated tests use a simulator.

### Containers

| Service | Local | Production | Why |
|---|---|---|---|
| `salespilot-api` | Yes | Yes | FastAPI, built from a Dockerfile |
| `salespilot-worker` | Yes | Yes | Same image, different command |
| `salespilot-email-worker` | Yes | Yes | Same image, different command. Holds the email key and stays independent of other jobs |
| `salespilot-db` | Yes | Yes | PostgreSQL 18 with a persistent named volume |
| `salespilot-migrate` | Runs once | Runs once | Applies database changes before start |
| `salespilot-frontend` | Yes | - | Development server; production serves built files from Caddy |
| `salespilot-caddy` | - | Yes | HTTPS and static files |
| `salespilot-tunnel` | Optional | - | Only when testing ElevenLabs calls |

Redis, a message broker and n8n are deliberately not included. PostgreSQL handles jobs, and n8n runs separately.

- Containers run as a non-root user, have health checks and use pinned image versions.
- `docker compose down` keeps the database volume; adding `-v` deletes it. Development instructions will warn about this.
- Images are built in CI and identified by commit, so rollback means starting the previous image. Migrations stay compatible with the previous version.
- Only ports 80 and 443 are public in production. SSH is key-only and restricted. PostgreSQL and the workers have no published ports.
- Any host that runs Docker containers would work. Compare delay from Kenya to candidate regions during the telephony tests.

**Why one server:** it is enough for a pilot and simple to operate. An outage stops the dashboard and the agent's tools together, so calls must fall back to a garage phone. Move PostgreSQL to a separate or managed server first when growth or uptime demands it.

### Configuration

| Type | Examples | Where |
|---|---|---|
| Secrets | Keys, tokens, database passwords | Environment-specific secret files outside Git; n8n and ElevenLabs credentials |
| Environment settings | n8n and ElevenLabs URLs, agent ID, timeouts, retry limits, send rate, retention periods | Environment variables, checked at startup |
| Provider limits | Monthly quota, concurrency, alert levels | `provider_quotas` table, changed without a deployment |
| Garage settings | Hours, approval, reminders, greeting | Database, edited in the dashboard |

The application refuses to start in staging or production with missing settings, plain HTTP provider URLs or known development secrets.

### Usage monitoring

| Resource | Measured by | Default alerts |
|---|---|---|
| n8n executions | Events we send, compared weekly with n8n's own count | 70%, 85%, 95% |
| ElevenLabs minutes and cost | Call durations, compared with the provider's usage | 70%, 85%, 95% |
| ElevenLabs simultaneous calls | Active conversations | 70% |
| SMS credit | Provider balance where available, and messages sent | Seven days of credit left |

Percentages are of the plan limit. We also forecast month-end use, so growth is noticed early. Alerts go through the email worker, because an n8n quota alert must not depend on n8n. The external uptime service also watches the email queue, so an email failure is still noticed.

Other alerts: outbox age, messages needing review, failed webhooks, low disk space, failed backups, uptime and errors. ElevenLabs can [disable a post-call webhook](https://elevenlabs.io/docs/eleven-agents/workflows/post-call-webhooks.md) after repeated failures, so failures there are urgent.

### Backup and recovery

| Item | Method |
|---|---|
| Production database | Encrypted, with continuous WAL archiving, stored with a different provider. Targets: lose at most 15 minutes of data, recover within 4 hours |
| Workflows, prompts and agent settings | Exported to the repository after every approved change; a weekly check reports differences from production |
| Secrets | Password manager with restricted access |
| Local SalesPilot database | Not backed up; recreated from migrations and invented data |
| Existing local n8n | Managed by its owner. Back up its database, volume and encryption key together; without the key, saved credentials cannot be recovered |

A restore is tested before the pilot and quarterly. If n8n Cloud is lost, import the workflows into a new instance, create new credentials and change the URL.

## Costs

Prices seen on 2026-12-25, before tax. Recheck before subscribing.

| Service | Development | Production starting point |
|---|---|---|
| [n8n](https://n8n.io/pricing/) | No subscription | Starter: €20/month billed annually, 2,500 executions. Pro: €50/month, 10,000 |
| [ElevenLabs](https://elevenlabs.io/pricing/agents) | Free (15 minutes) or Starter at $6/month (75 minutes) | Creator: $22/month, 275 minutes, 10 simultaneous calls. Pro: $99/month, 1,238 minutes, 20 calls |
| Server, backups, SMS, email, Kenyan number | None or sandbox | To be quoted |

- **n8n:** one execution per message. At an assumed 100 bookings per garage and three messages per booking, Starter covers about 8 garages and Pro about 33, before retries.
- **ElevenLabs:** extra minutes cost $0.08, plus language model and telephony costs. Calls above the simultaneous limit cost $0.16 per minute. An assumed 200 three-minute calls cost about $48 per garage before those extras.
- All garages share these limits.
- Costs are in euros and dollars while income is in shillings, so pricing needs an exchange-rate margin.
- Subscribe to n8n Cloud when production testing begins, not before.
