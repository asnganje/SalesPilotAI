# Roadmap

| Phase | Delivers | Done when |
|---|---|---|
| 0 | Design and repository | Design is approved |
| 1 | Docker, CI, migrations, the garage record and data separation, staff login, roles, account emails | Staff can log in with the right roles; tests with an invented second garage prove data stays separate |
| 2 | Garage configuration, customers, vehicles | The garage can be fully set up in the dashboard |
| 3 | Scheduling and calendar | Concurrent load tests produce no double-bookings; a change requested by a customer cannot be saved without a recorded staff check |
| 4 | Leads, outbox, staff notifications through n8n: Pushover, then email, then WhatsApp; then customer booking updates | Each channel recovers after an outage without affecting bookings or other channels; customers without consent are never messaged (staff record consent until voice arrives in Phase 5) |
| 5 | English voice: browser calls without an account first, then phone calls on any number ElevenLabs supports | 90% of scripted calls end correctly on each channel; a new visitor can open the garage's page, enter basic details and book without registering; callers cannot reach other people's bookings, and earlier bookings change only with an emailed code or through staff who have verified the customer |
| 6 | n8n Cloud, production hardening, legal review, pilot | A real garage is live |

## Start early

These have lead times and could change the design:

- **Pilot phone number:** not needed for Phase 5, but the pilot garage's customers need a number they can call. Choose it before Phase 6.
- **Legal review:** needed before a real garage goes live.
- **WhatsApp:** Meta business verification, a sender number and template approval are needed before the garage can use it.

## After the MVP

Appointment reminders, two-way WhatsApp, SMS, public booking page, calendar sync, other languages.

**More garages:** self-service signup, billing, M-Pesa, garage switching, a page address for each garage, and branches. Check n8n's terms for serving several businesses from one account before starting.
