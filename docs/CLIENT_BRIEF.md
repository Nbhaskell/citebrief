# Client Brief: Kestrel Hollow Plumbing (BRIEF-13, BRIEF-14)

> **Demo data only. The business and the owner are invented.**

This document is part of deliverable D1 (charter Section 4). The client is simulated. No real interview took place.
A label "(simulated)" marks each detail that the source files do not give.

## 1. The owner

- Name: Rosalind Tavares. Role: owner and master plumber. (Source: `citedesk/universe/facts.json`, `staff`;
  `docs/about.md`.)
- The owner handles complaints, refunds and disputes, policy exceptions, landlord and property-manager accounts, and
  supplier and partnership offers. (Source: `facts.json`, `staff`; `docs/about.md`.)
- The owner also works on site on some days. (simulated)
- The owner reads the morning checks on a laptop at home, before the first visit. (simulated)

## 2. The business

All facts in this section come from `citedesk/universe/facts.json` and the documents in `citedesk/universe/docs/`.

**Profile** (`facts.json` `business`; `docs/about.md`)
- Kestrel Hollow Plumbing is a residential plumbing service in Alderbrook (invented town).
- It serves homes and small residential buildings of up to 4 units.
- Office phone: 555-0171. Emergency line: 555-0172. Email: kestrelhollow@example.com.

**Staff** (`facts.json` `staff`; `docs/about.md`)
- The staff has 4 people: the owner, an office manager and dispatcher (Kenji Aldous), a lead technician
  (Obadiah Finch), and a technician (Lucia Marrow).
- The office manager handles scheduling, availability, rescheduling, and invoices.

**Services** (`facts.json` `services_offered`; `docs/services.md`)
- Emergency repair, drain and main sewer line cleaning, sewer line repair, leak detection and repair, slab leak repair,
  water heater service and replacement, fixture installation, inspection, and general repair.
- The business does no gas, electrical, HVAC, septic, well, irrigation, or mould work. It does not repair roof leaks.
  It does not work on commercial or industrial buildings.
  (Source: `facts.json` `policies.not_offered`; `docs/policies.md`.)

**Hours and closed dates** (`facts.json` `hours`; `docs/hours.md`)
- Office: Monday to Friday 07:30 to 17:00. Saturday 08:00 to 12:00. Sunday closed.
- Scheduled visits: Monday to Friday, arrivals 08:00 to 16:00. Saturday, arrivals 08:00 to 13:00.
- The emergency line answers 24 hours a day, every day, including holidays.
- Closed dates: 26 November 2026 (Thanksgiving Day), 25 December 2026 (Christmas Day), 1 January 2027
  (New Year's Day).

**Emergencies** (`facts.json` `emergencies`, `safety_instructions`; `docs/emergencies.md`)
- An emergency is a burst pipe, a leak that cannot be stopped, sewage backing up into the home, or flooding.
- A technician is usually dispatched within 2 hours. This is not guaranteed.
- For a gas smell, the customer must leave the building and call 911 or the gas utility.
- For a carbon monoxide alarm, the customer must leave the building and call 911.

**Service area** (`facts.json` `service_area`; `docs/service-area.md`)
- Core: Alderbrook Heights, Millrace, Old Quarry, Tamarind Park, Wren Common.
- Outer: Dunmore Flats and Saltmarsh, with a $40 travel fee. No other areas.

**Prices** (`facts.json` `pricing`; `docs/pricing.md`)
- Call-out fee: $89. Emergency call-out fee: $175. Labour: $115 per hour.
- Work over $300 needs a written estimate that the customer approves.
- Payment is due on completion. A late fee of 1.5% per month applies after 30 days.

## 3. The morning routine today

- The owner starts the checks at about 06:00, before the office opens at 07:30. (simulated)
- The owner opens three tools, one after the other: Citedesk, Citebook, and Citetally. (Charter Section 1.)
- The owner looks at the business documents when a closed date or a rule is not clear. (simulated)
- The owner writes urgent items on paper and then calls the office manager. (simulated)

## 4. The current pain

This section agrees with charter Section 1.

- The owner has no single view of the work at the start of the day.
- Urgent items are in three different tools:
  - Emergencies and late replies are in the inquiry queue (Citedesk).
  - Booking holds that expire are in the staff queue (Citebook).
  - Duplicate or unusual invoices are in the review desk (Citetally).
- The owner must open each tool to find what is urgent.
- A missed item can cost money or cause harm. Example: an emergency inquiry with no reply.
- Owner quote (simulated): "Before the day starts, no emergency can wait with no reply."

## 5. What the owner wants from the brief

This section agrees with charter Sections 2 and 3.1.

- The brief answers one question: **"What needs my attention today?"**
- The owner reads the brief in 2 minutes or less (300 words or fewer in the prose sections, assumption A3).
- The brief has three sections: "Act today", "Today's schedule", and "Since yesterday".
- Safety items come first, then money items, then deadline items.
- Each item links to its source tool.
- The brief takes no action. It sends no message and changes no booking, inquiry, or invoice.
- The brief is built at 06:00 (America/Los_Angeles) every day. On a closed day, the schedule section says
  "Closed today".

**Assumption A2.** The owner wants one brief each morning, not alerts during the day. This assumption is accepted
(D-016). Synthetic data cannot test it.

## 6. Morning checks and time today (BRIEF-14)

Every time value is an **Assumption**. The project is synthetic, and no real interview took place.

| Check | Where | What the owner looks for | Time today (assumption) |
|---|---|---|---|
| New emergency and safety inquiries | Citedesk | Emergencies, gas or CO reports, urgent items | Assumption: 3 min |
| Inquiries with no reply | Citedesk | Emergencies with no reply after 30 min; others after 1 business day | Assumption: 3 min |
| Holds and staff-queue actions | Citebook | Holds and actions that expire before the office closes | Assumption: 3 min |
| Today's bookings | Citebook | Visits, arrival windows, and emergency bookings for today | Assumption: 3 min |
| Invoice review flags | Citetally | Duplicate suspects and amount outliers | Assumption: 3 min |
| Invoices due soon | Citetally | Invoices due today or tomorrow | Assumption: 2 min |
| Closed dates and rules | Business docs | A closed date today; hours and emergency rules | Assumption: 1 min |
| Notes and call to the office | None (paper and phone) | A list of urgent items to share | Assumption: 2 min |
| **Total** | | | **Assumption: 20 min** |

**Comparison with the target.** The assumed time today is 20 minutes. The brief target is 2 minutes or less
(charter Section 2). The brief can save about 18 minutes each morning, a 90% decrease. This value is an assumption.
The project does not measure it.
