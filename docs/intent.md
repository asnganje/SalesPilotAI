# Intent

**Goal:** a garage never loses a booking because nobody answered the phone.

**First version:** one garage in Kenya. More garages can be added later.

**Problem:** small garages miss calls while working, and each missed call can be a lost job.

**Solution:** an AI receptionist that customers reach by phone or from their browser, and that answers, books and records enquiries, plus a dashboard where staff manage the schedule.

## Users

| User | Needs |
|---|---|
| Customer | Open the garage's page, enter basic details and talk to the receptionist, or call by phone; get an answer, book, know the booking's status, and change it safely with an emailed code or help from staff. No account and nothing to install |
| Garage owner, manager | Configure the garage, see bookings and results |
| Service advisor | Manage appointments, customers and leads; verify customers who need help changing a booking |
| Technician | View appointments |
| SalesPilot administrator | Set up the garage, monitor usage |

## Principles

- One automotive garage in Kenya first, without blocking more garages, other countries or other appointment-based businesses later.
- The garage is one independent business. Branches are not modelled in the MVP.
- The AI never invents prices or slots, and a person is always reachable.
- Booking is easy; changing a booking needs proof. The customer uses an emailed code, or staff verify them first.
- The garage's details and rules are configuration, not code.
- Keep the MVP small: notify staff by push, email or WhatsApp, and send customers booking status only; no SMS, reminders or marketing.

## Success

- No double-bookings, and no customer sees another customer's data.
- No earlier booking is changed at a customer's request without an accepted code or a recorded staff check.
- At least 90% of scripted test calls end correctly before a real garage goes live.
- Bookings keep working when notifications are down.
