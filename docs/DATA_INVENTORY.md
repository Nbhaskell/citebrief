# Data Inventory: Citebrief

Version 1.0 (BRIEF-27). Each field that Citebrief reads, its source, and whether it is personal data. The field list
matches the contracts in `docs/BACKEND_SCHEMA.md`.

Demo data only. All values are invented, in the sister projects and in the generated days. "Personal data" below
means a field that would hold information about a person if the tool ran on real business data. E9 uses this list to
decide what may go to a hosted model.

## 1. Fields

| Source | Field | Personal data | Why | Goes to the model |
|---|---|---|---|---|
| Citedesk | `id` | No | Internal number | Yes, as the item key |
| Citedesk | `received_at` | No | Time only | Yes, as a computed value |
| Citedesk | `status`, `urgency`, `escalation_reasons`, `safety_patterns` | No | Codes | Yes, as facts |
| Citedesk | `text` | **Yes** | Free text from a customer; can hold a name, phone number, email, or address | Only inside a data block (REQ-13) |
| Citebook | `reference`, `id` | No | Internal numbers | Yes, as the item key |
| Citebook | `service_name` | No | Name of a service | Yes |
| Citebook | `area` | No | Service area name, not an address | Yes |
| Citebook | `status`, `action_type`, `escalation_reason`, `safety_patterns` | No | Codes | Yes, as facts |
| Citebook | `starts_at`, `ends_at`, `hold_expires_at`, `expires_at`, `created_at`, `updated_at` | No | Times only | Yes, as computed values |
| Citebook | `text` (action summary) | **Yes** | Can repeat what a customer wrote | Only inside a data block (REQ-13) |
| Citebook | `open_slots` | No | Times only | No (counts only) |
| Citetally | `document_id`, `invoice_number` | No | Internal and vendor numbers | Yes |
| Citetally | `vendor_name` | No | A business name | Yes |
| Citetally | `document_status`, `entry_type`, `failed_checks`, `currency` | No | Codes | Yes, as facts |
| Citetally | `total_cents`, `entry_date`, `due_date`, `received_at` | No | Amounts and dates | Yes, as computed values |
| Business | office hours, closed dates, time zone | No | Business facts | No |

## 2. Fields left out on purpose

These sister fields hold personal data, and the brief does not need them. The contracts refuse them as unknown
fields.

| Source | Fields left out |
|---|---|
| Citedesk | `sender_name`, `sender_email`, `thread_id`, extraction fields (address area, contact preference) |
| Citebook | customer `name`, `phone`, `email`, `address`, `zip_code`; message bodies |
| Citetally | page images, page text, line items, `notes` |

## 3. Controls

- Contracts refuse unknown fields, so a new personal field cannot enter by accident (`tests/test_contracts.py`).
- Generated days take names only from `fixtures/names.json`, which lists invented names from the sister projects.
  `python -m tools.check_sets` fails on any other name pair in a text.
- Phone numbers are 555-01xx and email addresses are at `example.com`. The pre-commit hook and CI check every tracked
  file (`tools/check_personal_info.py`).
- Logs hold IDs and codes only (REQ-19). The brief never quotes `text` fields (REQ-11).
- A hosted model receives only synthetic data (charter Section 7). E9 records the exact data sent.
