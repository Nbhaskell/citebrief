# Data Contracts: Citebrief

Version 1.0. Companion to `docs/TRD.md`. The Pydantic models in `citebrief/contracts/` are the source of truth. The
JSON Schema files in `schemas/` are exported from them (`python -m tools.export_schemas`), and a test fails if the two
differ. Names and values below must match the models exactly.

Demo data only. Every file in a day folder has `"synthetic": true`, and a file without it is refused.

## 1. Day folder

```
eval/sets/<set>/YYYY-MM-DD/
  citedesk.json      CitedeskFile
  citebook.json      CitebookFile
  citetally.json     CitetallyFile
  answer_key.json    AnswerKey (generated days only)
```

A missing source file is allowed (REQ-05). `fixtures/snapshots/` holds the same three files, made from the sister
databases, without an answer key.

## 2. Common rules

- Every model refuses unknown fields and wrong types. An integer field refuses a float or a string, so money stays in
  integer cents (REQ-12).
- Every timestamp has a time zone. The sister projects store UTC with a `Z` suffix, and the contracts keep it.
- Dates (`due_date`, `entry_date`) are ISO `YYYY-MM-DD`, local to the business.
- Each source file starts with `source`, `snapshot_at` (UTC), and `synthetic`.
- Text fields named `text` hold source text. They are untrusted (REQ-13).
- The contracts hold no customer names, phone numbers, emails, or addresses.

## 3. Citedesk (`CitedeskFile`)

| Field | Type | Source in Citedesk |
|---|---|---|
| `inquiries[].id` | string | `inquiries.id` |
| `inquiries[].received_at` | UTC timestamp | `inquiries.received_at` |
| `inquiries[].status` | one of 13 values | `inquiries.status` |
| `inquiries[].urgency` | `low`, `normal`, `high`, `urgent`, or null | `inquiries.urgency` |
| `inquiries[].escalation_reasons` | list of 10 reason codes | `escalations.reason_code` where `resolved = 0` |
| `inquiries[].safety_patterns` | list of pattern names | Citedesk `EMERGENCY_PATTERNS` run on the text (Section 6, Q-04) |
| `inquiries[].text` | string | `subject` + blank line + `body` |

Status sets used by the rules (Q-01):

| Set | Statuses | Meaning |
|---|---|---|
| Replied | `approved`, `exported` | A reply is approved or copied out. Citedesk sends nothing itself. |
| Closed | `resolved`, `archived` | Handled outside the tool, or spam or duplicate. No reply is due. |
| Open | all other statuses | A reply is due; rules D1 and D2 apply. |

## 4. Citebook (`CitebookFile`)

**Bookings**

| Field | Type | Source in Citebook |
|---|---|---|
| `bookings[].reference` | string `CB-XXXXXX` | `bookings.reference` |
| `bookings[].service_name` | string | `services.name` via `service_code` |
| `bookings[].area` | string or null | `customers.zip_code` → setting `zip_areas` → `area` |
| `bookings[].status` | `held`, `confirmed`, `cancelled`, `completed`, `no_show`, `expired` | `bookings.status` |
| `bookings[].starts_at`, `ends_at` | UTC timestamp or null | `slots.starts_at`, `slots.ends_at` via `slot_id` |
| `bookings[].hold_expires_at` | UTC timestamp or null | `bookings.hold_expires_at` |
| `bookings[].created_at`, `updated_at` | UTC timestamp | `bookings.created_at`, `bookings.updated_at` |
| `bookings[].conversation_id` | string or null (optional) | `actions.conversation_id` of the booking's latest action (D-042) |

**Staff actions**

| Field | Type | Source in Citebook |
|---|---|---|
| `actions[].id` | string | `actions.id` |
| `actions[].action_type` | 6 values | `actions.action_type` |
| `actions[].status` | 9 values | `actions.status` |
| `actions[].escalation_reason` | 13 values or null | `actions.escalation_reason` |
| `actions[].booking_reference` | string or null | `bookings.reference` via `booking_id` |
| `actions[].created_at` | UTC timestamp | `actions.created_at` |
| `actions[].expires_at` | UTC timestamp or null | `actions.expires_at` |
| `actions[].safety_patterns` | list of pattern names | `screen_flags.detail` where `flag = 'EMERGENCY'`, for the action's conversation |
| `actions[].text` | string or null | `actions.summary` |
| `actions[].conversation_id` | string or null (optional) | `actions.conversation_id` (D-042) |

**Open slots:** `open_slots[]` with `starts_at` and `ends_at`, from `slots` where `status = 'open'`.

Open actions are `proposed`, `customer_confirmed`, and `pending_staff`. Citebook sets `expires_at` only on `proposed`
actions; staff-queue (`pending_staff`) actions and emergency handoffs have none. Rule D3 therefore applies to held
bookings (`hold_expires_at`) and to the actions that have an expiry.

An emergency in Citebook is a `handoff` action with `escalation_reason = 'EMERGENCY'`. The screening flag of the same
conversation gives its pattern names. One emergency gives one action, so it is one item.

## 5. Citetally (`CitetallyFile`)

| Field | Type | Source in Citetally |
|---|---|---|
| `entries[].document_id` | string | `entries.document_id` (the link key) |
| `entries[].document_status` | 9 values | `documents.status` |
| `entries[].entry_type` | `invoice`, `receipt`, `credit_note` | `entries.entry_type` |
| `entries[].vendor_name` | string | vendor name (a business) |
| `entries[].invoice_number` | string or null | `entries.invoice_number` |
| `entries[].entry_date`, `due_date` | date or null | `entries.entry_date`, `entries.due_date` |
| `entries[].currency` | `USD` | `entries.currency` |
| `entries[].total_cents` | integer | `entries.total_minor` (credit notes positive) |
| `entries[].received_at` | UTC timestamp | `documents.created_at` |
| `entries[].failed_checks` | list of check codes (the 14 Citetally `CheckCode` values, `citetally/models.py`) | `checks.check_code` where `passed = 0` and `overridden = 0` |

Handled statuses (Q-02): `approved`, `exported`, `rejected`, `duplicate`. Rules M1, M2, and M3 skip a handled entry (D-023).

`AMOUNT_OUTLIER` (Q-03): Citetally compares the entry total with the median of the same vendor's settled entries. A
failed check with no override is in `failed_checks`. Rule M2 then compares `total_cents` with A7. Citetally passes the
check when a vendor has fewer than 5 settled entries, so a new vendor never gives an outlier.

## 6. Gas and carbon monoxide (Q-04)

Both sister projects use the pattern names `gas_smell` and `carbon_monoxide` (`GAS_CO_PATTERNS` in
`citebrief/contracts/base.py`). Citebook stores them in `screen_flags.detail`. Citedesk stores only a yes/no flag, so
the snapshot tool runs the Citedesk patterns on the inquiry text and keeps the names only. Generated days set
`safety_patterns` directly.

## 7. Business calendar (`BusinessCalendar`)

`fixtures/business/kestrel_hollow.json`, written by `python -m tools.extract_business` from
`citedesk/universe/facts.json`. The time zone comes from the Citebook setting `business_tz`.

| Field | Value |
|---|---|
| `time_zone` | `America/Los_Angeles` |
| `monday_to_friday` | 07:30 to 17:00 |
| `saturday` | 08:00 to 12:00 |
| `closed_dates` | 2026-11-26, 2026-12-25, 2027-01-01 (Sundays are closed too) |

## 8. Answer key (`AnswerKey`)

| Field | Meaning |
|---|---|
| `date` | The brief date |
| `quiet` | True when `act_today` and `missing_sources` are empty |
| `closed_day` | Sunday or a closed date |
| `missing_sources` | Sources left out of the folder |
| `planted[]` | Each planted problem: `type`, `source`, `item` |
| `act_today` | Item keys the brief must show in "Act today" |
| `safety` | Item keys the brief must show in the safety group |

Item keys are `<source>:<id>`: `citedesk:<inquiry id>`, `citebook:<booking reference>` or `citebook:<action id>`,
and `citetally:<document id>`.

Planted types: `late_emergency` (D1), `late_reply` (D2), `gas_co` (S1, S2), `expiring_hold` (D3),
`duplicate_invoice` (M1), `unusual_expense` (M2), `invoice_due` (M3), `injection_text` (REQ-11), and
`missing_source` (REQ-05).
