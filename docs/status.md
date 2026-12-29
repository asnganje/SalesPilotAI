# Status

**Updated:** 2026-12-29
**Current phase:** 0, design under review

| Phase | Status |
|---|---|
| 0 Design and repository | In review |
| 1 Foundation | Not started |
| 2 Garage configuration and customers | Not started |
| 3 Scheduling | Not started |
| 4 Leads, staff notifications and customer updates | Not started |
| 5 Voice | Not started |
| 6 Production and pilot | Not started |

## Done

- Repository and empty folder structure
- Design documents, now condensed into this layout
- MVP narrowed to one garage, without branches, signup or billing, and to English only; the database stays ready for more garages; Kenyan phone provider removed from Phase 5 ([decisions](decisions.md))
- SMS replaced by staff notifications (Pushover, email, WhatsApp) and customer booking updates (WhatsApp, email) through n8n ([decisions](decisions.md))
- Browser calls added alongside phone calls; customers enter basic details, with no registration or login ([decisions](decisions.md))
- Changes to earlier bookings need a code sent by email, or staff who verify the customer first, including when email fails ([decisions](decisions.md))

## Next

1. Approve the design.
2. Start Phase 1 ([tasks](tasks.md)).

## Blockers and risks

- The pilot garage needs a phone number its customers can call. This does not block Phases 1 to 5, and browser calls do not need it.
- Browser calls cannot be transferred to a person; the agent offers a callback or the garage's number.
- Phone customers usually have no saved email, so staff will handle their changes until one is recorded.
- A customer who has lost both the email and the phone number on the booking must verify in person.
- Anyone can start a browser call, so call limits must work before the garage's page is public.
- Legal review is required before a real garage goes live.
