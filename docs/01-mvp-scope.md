# MVP scope

**Goal:** a garage never loses a booking because nobody answered the phone.

**Users:** garage owner, manager, service advisor, technician (read-only), and the SalesPilot platform administrator. Customers interact by phone and SMS and have no login.

**Market:** automotive garages. The scheduling core stays free of garage-only rules so other appointment-based businesses can follow, but none are supported in the MVP.

## In scope

| Area | Included |
|---|---|
| Garage account | Organization, one or more locations, staff invitations by email, roles, password reset by email |
| Configuration | Services, durations, prices, opening hours, closures, bays, technicians, booking rules |
| Customers | Customer and vehicle records, search, history |
| Scheduling | Availability, booking, rescheduling, cancellation, day and week calendar |
| Leads | Enquiries that did not become bookings, status, assignment, follow-up date |
| Voice | In English: answer inbound calls, answer questions from configured data, book, reschedule, cancel, take a message, hand off to a person |
| Messages | Booking confirmation, change, cancellation and reminder by SMS, sent through n8n |
| Insight | Calls answered, bookings made, leads open, no-shows |
| Operations | Audit log, call usage per garage, provider quota alerts, backups, monitoring |

Pilot garages are onboarded by us and invoiced manually.

## Out of scope

| Excluded | When |
|---|---|
| Outbound calls and marketing campaigns | Later, after consent and legal review |
| Swahili voice | When it passes real Kenyan call tests, after English |
| Storing call audio | Not planned; transcripts only |
| Other business types | After the garage product is proven |
| WhatsApp | First channel after the MVP |
| Public web booking page | After the MVP; it can reuse the scheduling service |
| Google Calendar and garage software sync | Later |
| Self-service signup, subscriptions, M-Pesa | Phase 7 |
| Job cards, parts, stock, repair invoicing | Not planned; this is garage management software |
| Native mobile apps | Not planned; the dashboard works on phones |

## Configurable per garage

- Service duration, buffer time, price type (`fixed`, `from`, `quote_only`), and which resource types a service needs
- Hours per location and weekday, including split shifts; holidays and one-off closures
- Slot interval, minimum notice, how far ahead customers can book, cancellation cut-off
- Automatic confirmation (default) or staff approval
- Reminder timings and message wording per language
- Greeting, handoff number, and what the agent does outside opening hours

A garage without named bays or technicians creates generic units, such as "Bay 1" to "Bay 3", to express its capacity.

**MVP limit:** one appointment is one continuous period within a working day. Multi-day repairs are booked as a drop-off or diagnosis, and staff manage the rest.

## Success criteria

- No double-bookings, including under concurrent load tests
- No access between garages, proven by automated tests on every tenant table
- A booking survives an n8n or SMS outage, and its message is sent after recovery if still useful, never twice automatically
- The same n8n workflows pass their tests on self-hosted n8n and n8n Cloud with only configuration changes
- Quota alerts are raised before a provider limit is reached
- At least 90% of a scripted call set ends in the correct outcome before a real garage goes live
- The agent never states a price or slot that did not come from the API

## Phases

Phase 0 covers the design and an empty Git repository. The rest of the technical foundation is in Phase 1.

| Phase | Delivers |
|---|---|
| 0 | This design, and the Git repository |
| 1 | Dockerfile, Docker Compose, CI, migrations; then tenancy, login and roles |
| 2 | Garage configuration, customers, vehicles |
| 3 | Scheduling and calendar |
| 4 | Leads, outbox, SMS through the existing self-hosted n8n |
| 5 | English voice (after the telephony tests pass), then Swahili evaluation |
| 6 | Move to n8n Cloud, production hardening, legal review and pilot |
| 7 | Self-service signup, billing, M-Pesa |

The telephony tests need provider accounts and a Kenyan number, which can have lead times. Start them alongside Phase 1. Begin the legal review and n8n's written confirmation early too, because either could change the design.
