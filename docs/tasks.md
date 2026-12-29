# Tasks

Detailed tasks are added when a phase is about to start.

## Phase 0: design

- [x] Create the repository and folder structure
- [x] Write the design documents
- [ ] Review and approve the design

## Phase 1: foundation

- [ ] Dockerfiles, Docker Compose and `.env.example`
- [ ] FastAPI app with configuration and health checks
- [ ] PostgreSQL roles, Alembic and first migration
- [ ] CI: lint, tests, dependency and secret scans
- [ ] Garage record (`organizations`) and its setup command, users and memberships
- [ ] Row-level security, tested with an invented second garage
- [ ] Staff login, sessions and roles
- [ ] Email worker, password reset and staff invitations
- [ ] React app shell with staff login

## Alongside Phase 1

- [ ] Find a Kenyan data protection lawyer
- [ ] Check Pushover's licence, limits and data terms
- [ ] Check WhatsApp Cloud API pricing for Kenya, template rules and data terms
- [ ] Draft the customer consent question and WhatsApp templates for legal review
- [ ] Draft the booking code email and a short guide for staff on verifying customers

## To prove in Phase 3

- [ ] The dashboard refuses a change requested by a customer until staff record how they verified them
- [ ] The audit log shows who made each change and which check was used

## To prove before Phase 5

- [ ] A browser call connects with a server-issued token on Android Chrome and iPhone Safari over mobile data
- [ ] The conversation ID returned with the token matches the one in tool calls and the post-call webhook
- [ ] A new visitor can open the page, enter basic details, call, book and see the booking reference without registering
- [ ] The agent receives the typed details and does not ask for them again
- [ ] Call limits stop repeated anonymous calls without blocking customers who share a mobile IP address
- [ ] The agent hears a spoken booking reference and a 6-digit code correctly
- [ ] A code email arrives fast enough to use during the call
- [ ] An earlier booking cannot be seen or changed without an accepted code, whatever the caller tells the agent
- [ ] A customer without an email, or whose code does not arrive, reaches staff by transfer or callback request
- [ ] A test number supported by ElevenLabs reaches the agent
- [ ] The called number and conversation ID reach our webhook
- [ ] A call transfers to a test phone
- [ ] Delay, English accuracy and cost per minute are acceptable

## To prove before the Phase 6 pilot

- [ ] Customers can call the pilot garage's number at an acceptable price
- [ ] Calls transfer to the garage's phone, and forward to it when the agent is down
