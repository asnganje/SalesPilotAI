# MVP specification

The MVP serves one garage. The database is ready for more, but nothing in the product manages several garages yet.

## In scope

| Area | Included |
|---|---|
| Accounts | Staff only, for one garage created by a setup command; roles; staff invitations and password reset by email |
| Configuration | Services, prices, hours, closures, bays, technicians, booking rules |
| Customers | Customer and vehicle records, search, history |
| Scheduling | Availability, book, reschedule, cancel, day and week calendar; staff record how they verified a customer who asks for a change |
| Leads | Enquiries and callback requests, status, assignment, follow-up date |
| Customer app | Mobile-friendly web page for the garage: short details form, browser call to the agent, a box for the booking code and a summary of what was booked on that call; no account |
| Voice | Inbound English calls by phone or browser: answer questions, book, reschedule or cancel (earlier bookings need an emailed code), record an enquiry, hand off to a person |
| Notifications | Staff: Pushover, email or WhatsApp. Customers: booking status by WhatsApp or email |
| Insight | Calls answered, bookings, open leads, no-shows |
| Operations | Audit log, usage tracking, quota alerts, backups |

## Two ways to talk to the agent

| | Browser call | Phone call |
|---|---|---|
| How | Open the garage's page, enter basic details, press **Talk to us** | Dial the garage's number |
| Account | None | None |
| Customer details | Typed in a short form before the call | Caller ID; the agent asks for the rest when needed |
| Customer pays for | Internet data | The phone call |
| To find an earlier booking | Booking reference and vehicle registration | Caller ID and vehicle registration |
| To change it | Code sent to the email on the booking, typed on the page; or staff | Code sent to the email on the booking, read to the agent; or staff |
| Reaching a person | Agent records a callback request; the page shows a **Call the garage** button | Agent transfers the call |

- Both use the same agent, tools and booking rules, and both appear in the same call history, marked by channel.
- The browser asks for the microphone only when the customer starts a call. If it is refused or the call cannot connect, the page shows the phone number.
- Customers never register or log in.
- The browser form asks for name and phone number (required), and email address and vehicle registration (optional). It explains that without an email, only staff can change the booking later. There is no password, and no code is needed to call or book. The agent already has these details, so it confirms them when booking instead of asking again.

## Changing an earlier booking

Finding a booking is not enough to change it. The customer needs a code sent by email, or help from staff.

| Change | With an emailed code | Through staff |
|---|---|---|
| Date, time or service; cancellation | Yes | Yes |
| Customer name, phone number or vehicle registration | Yes | Yes |
| Email address | No, because codes are sent to it | Yes |

- The code goes only to the email already saved with the booking, never to one given during the call.
- A code has 6 digits, works once, for one booking and one call, and expires after 10 minutes or 5 wrong attempts. The number of codes sent per booking is limited.
- Once the code is accepted, the customer can make several changes to that booking until the call ends.
- The agent reveals nothing about the booking before the code is accepted. It gives the same answer whether the booking was not found or has no email, and offers staff help.
- If the code does not arrive, or the customer cannot use their email, they can ask for a new code or call the garage and ask for staff. The agent offers this, and on a browser call the page shows the **Call the garage** button beside the code box.
- On a phone call the agent transfers the customer to staff. If nobody answers, or on a browser call, it can record a callback request.
- Staff must verify the customer before making any change the customer asks for: they call back the number already on the booking, or check in person. Caller ID, the booking reference or the vehicle registration alone is not enough, and a problem with email is no reason to skip the check. If staff cannot verify the customer, the booking stays unchanged.
- The dashboard does not save a change requested by a customer until staff record which check they used.
- A booking made on the same call can be corrected without a code until that call ends.
- Codes are sent even if the customer declined booking updates, because they asked for the code.

## Staff notifications

| Event | Sent when |
|---|---|
| New booking | A call creates an appointment; says if it needs approval |
| Booking changed or cancelled | A caller changes an existing appointment |
| New lead | A caller leaves an enquiry or asks for a callback, including for help changing a booking |

The garage chooses its recipients, and the channel and events for each one. WhatsApp recipients must opt in first.

## Customer booking updates

| Event | Message says |
|---|---|
| Booking received, needs approval | The garage will confirm; the booking is not final yet |
| Booking confirmed | Confirmed, whether automatically or by staff |
| Booking declined | Not accepted; call the garage for another time |
| Booking rescheduled | The new date and time |
| Booking cancelled | Cancelled |

- Updates are sent whether the change came from a call or the dashboard. The garage can turn them off.
- The agent still reads the booking back on the call, then asks whether the customer wants updates and confirms the WhatsApp number. No consent means no messages.
- WhatsApp is the default because the agent already has a phone number. Email is used when the customer prefers it and typed an address in the browser form or gave one to staff; the agent does not take email addresses by voice.
- Messages include the garage's phone number and say that replies are not read, except STOP, which ends WhatsApp updates.
- If a customer has no consent or channel, or a message fails, the dashboard marks the appointment **Call customer** so staff phone them. This is skipped when the customer already heard the news on the call.

## Key rules

- Bookings confirm automatically by default; the garage can require staff approval.
- An appointment is one continuous period within a working day.
- Services have a duration, buffer and price type (`fixed`, `from`, `quote_only`).
- Changing an earlier booking or its customer details needs a code sent to the email on the booking, or staff who have verified the customer ([rules](#changing-an-earlier-booking)).
- Details given in a browser call are unverified. The booking gets a new customer record, never linked automatically to an existing one; the agent does not reveal that a match exists, and the dashboard shows staff the possible match.
- The agent says it is an AI and that the call is transcribed.
- Call audio is not stored.

## Out of scope

- SMS, appointment reminders and marketing messages
- Booking, changing or chatting by WhatsApp or email; customers call by phone or browser and staff use the dashboard
- Outbound calls and marketing
- More than one garage, switching between garages, and branches
- Any language other than English
- Public booking form, text chat with the agent, and calendar sync
- Live browser calls to a human member of staff
- Self-service signup, billing and M-Pesa
- Job cards, parts, stock and repair invoicing
- Native mobile apps
