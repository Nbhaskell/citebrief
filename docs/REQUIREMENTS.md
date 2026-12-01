# Requirements: Citebrief

Demo data only. The business, its owner, and all its data are invented.

**Version:** 0.2, approved 2026-11-23 (D-018).
**Sources:** charter v1.2 (Sections 2, 3, 3.1, 5, 7), decisions D-006 to D-017, the E6 epic, and
`docs/CLIENT_BRIEF.md`. The technical design is in `docs/TRD.md`. Section 7 lists the details that this document adds to the charter.

Each requirement has an ID and a test idea. "Owner" means the simulated business owner only.
All times are America/Los_Angeles unless a UTC value is given.

## 1. Must have

### Sources and clock

| ID | Requirement | Test idea |
|---|---|---|
| REQ-01 | Read Citedesk inquiries, classifications, and escalations from a fixture in the Citebrief data contract. | Load the Citedesk fixture; it passes schema validation and gives the expected item count. |
| REQ-02 | Read Citebook bookings, slots, holds, and the staff queue from a fixture in the contract. | Same as REQ-01, for the Citebook fixture. |
| REQ-03 | Read Citetally entries and checks from a fixture in the contract. The snapshot comes from the Citetally database; the CSV export is a cross-check only. | Same as REQ-01, for the Citetally fixture; entry totals match the CSV export of the same snapshot. |
| REQ-04 | Read office hours and closed dates from the Kestrel Hollow documents. Read the reply times (A6), the outlier threshold (A7), and the base URL of each source from config. | Saturday office hours and the closed date 2026-11-26 match `citedesk/universe/`; with A7 set to 30000 cents, a 25000-cent outlier stays out of "Act today". |
| REQ-05 | Build the brief when a source is missing or broken. Name each missing or broken source at the top of the brief. | Three cases build a brief with the correct lines: one fixture removed, one fixture corrupt, two fixtures removed. |
| REQ-06 | Use a fixed as-of time: 06:00 on the brief date. "Today" is the as-of time to the end of today's office hours. Do not read the real clock in the pipeline. | The brief of 2026-11-24 has the as-of time 2026-11-24T14:00Z; building the same day twice at different real times gives the same brief. |

### Ranking and content

| ID | Requirement | Test idea |
|---|---|---|
| REQ-07 | Rank items with the rules in Section 4, in code. | One unit test for each rule in Section 4. |
| REQ-08 | Show the three sections "Act today", "Today's schedule", and "Since yesterday", in that order, inside the page layout in Section 3. | The page has the three headings in order on a normal day, a quiet day, and a closed day. |
| REQ-09 | Show a maximum of 5 items in "Act today". Safety items do not count toward the maximum. If items are left out, show the overflow line: "1 more item in the source tools" or "N more items in the source tools". | A day with 3 safety items and 6 other items shows 3 + 5 items and "1 more item in the source tools"; with 7 other items, "2 more items in the source tools". |
| REQ-10 | Show "Today's schedule" as a table from code, with a maximum of 10 rows. If jobs are left out, show "N more jobs in Citebook". On a closed day, show "Closed today". A row whose booking has a Citebook conversation links to it (base URL + conversation ID); a row with no conversation has no link (D-046). | A day with 12 jobs shows 10 rows and "2 more jobs in Citebook"; the brief of 2026-11-26 shows "Closed today". |
| REQ-11 | Fill "Since yesterday" only with counts and totals from code. For each item with the Citedesk flag `INJECTION_SUSPECTED` or the Citetally check `SUSPICIOUS_TEXT`, add one fixed line with the item ID. Never quote source text in the brief. | One flagged item from each source gives one line each, with the ID and without the item text. |
| REQ-12 | Store and compute all money as integer cents. | Totals equal the sums of the cent values; a float in a money field fails validation. |
| REQ-13 | The model writes sentences only, from the ranked items. Source text goes into the prompt only inside marked data blocks. | The prompt for a day with planted instruction text has that text only inside the data-block markers. |

### Checks

| ID | Requirement | Test idea |
|---|---|---|
| REQ-14 | Check every number, date, and link in the model text against the computed data. Also check that every "Act today" item is present and that no urgent word is on an item that is not urgent, and that no raw code is in a sentence (D-047). | The red-team file has one stopped case for each of: a wrong number, a wrong date, a link to an unknown ID, a missing "Act today" item, an urgent word on a non-urgent item, and a raw code. It also has a correct sentence for each case, which passes. |
| REQ-15 | On a failed check, retry once. If the retry fails, replace each failed sentence with the fixed template text for its item, and show a warning banner. | A fake provider that returns a wrong number twice gives the template sentence and the banner; one that is wrong once and correct on the retry gives no banner. |
| REQ-16 | On a quiet day, show "Nothing needs action today" (E6) from code. If a source is missing, show "Nothing urgent in the sources that loaded. <Source> data is missing." instead, and do not count the day as a quiet day. | A quiet day shows the first text, and the model is not called for "Act today"; a quiet day with Citetally missing shows the second text and is scored as not quiet. |

### Model, records, and page

| ID | Requirement | Test idea |
|---|---|---|
| REQ-17 | Send all model calls through `ModelProvider`. Support the local model (Ollama `qwen3:8b`, the default) and one hosted model. Hosted mode fails at startup unless `CITEBRIEF_ALLOW_HOSTED=true`. | Hosted provider with the switch off fails at startup; the test suite runs with a fake provider and no network. |
| REQ-18 | Record the prompt version, the model, and the settings with each brief. | Each saved brief has these three fields. |
| REQ-19 | Logs hold IDs and codes only, not source text. | Run a day with planted text; no log line contains the planted text. |
| REQ-20 | Show the brief as a web page. Each item has a link made from the base URL of its source and the item ID (for Citebook, the conversation ID; D-042). The page has no control that sends a message or changes data. | Each link equals base URL + ID; a scan of the page finds no form, no POST, and no send or change button. |
| REQ-21 | Render model text and source-derived text as text, never as HTML. | Planted HTML in a source shows as plain characters on the page. |
| REQ-22 | A print style for the page: no navigation, black text, links printed with their target. | Print preview of a normal day shows the three sections and the link targets. |

### Evaluation

| ID | Requirement | Test idea |
|---|---|---|
| REQ-23 | Build the evaluation sets in charter Section 5: development 30 days (10 quiet), sealed 20 days (10 quiet), 2 or more closed days in each, and each planted problem type 3 or more times in each set. Each day has an answer-key file. | A set-check script counts days, quiet days, closed days, and planted types, and fails on a shortfall. |
| REQ-24 | Score each brief against its answer key and report each charter Section 5 metric against its target. Also report the highest false-alarm count in one brief, the false alarms on quiet days, first-pass accuracy for each model, and the total page word count. | The scoring script on a hand-made two-day set gives the expected numbers. |

## 2. Should have

| ID | Requirement | Test idea |
|---|---|---|
| REQ-25 | Keep the prose sections ("Act today" and "Since yesterday") at 300 words or fewer. If a brief is longer, record a warning with the brief. | Word count on each evaluation brief; a long fixture day records the warning. |
| REQ-26 | The printed normal-day brief fits on one page. | Print preview of a normal development day is one page. |
| REQ-27 | A page for a past brief, chosen by date. | Open a stored date; the page shows that day's brief. |
| REQ-28 | Accessibility: keyboard use, contrast, and a 360 px width. | Manual check and an automated contrast check (E8). |
| REQ-29 | A response cache for the hosted provider. | The second run of the same day makes no hosted call. |

## 3. Brief layout

The page shows these parts, from top to bottom.

1. **Header.** The brief date, the as-of time, and the "Demo data" label.
2. **Warnings.** The warning banner (REQ-15) and one line for each missing or broken source (REQ-05). Not shown when
   there is nothing to show.
3. **Act today.** The ranked items from Section 4, in rank order, with the limit in REQ-09. Each item has one or two
   sentences and a source link. On a quiet day, the fixed text from REQ-16.
4. **Today's schedule.** A table from code: start time, job (with its Citebook link when the booking has a
   conversation), area, and status of each booking today (REQ-10). Under
   the table: notes for holds and staff actions that expire after today's close (rule D3).
5. **Since yesterday.** Counts and totals from code for the 24 hours before the as-of time: new inquiries, new
   bookings, cancellations, expired holds, and invoices received with their total. Then the fixed lines from REQ-11.
6. **Footer.** One short line that names the model and the prompt version (or says that no model was used). The
   prompt version, the model, and the settings (REQ-18) are in a closed "Details" element and in the print copy (D-044).

## 4. Ranking rules

Each rule is one function with one unit test. Rules run on items that the connectors made from the fixtures. A rule
decides only whether an item goes to "Act today", in which group, and with which deadline.

**Business days and close time.** Business days are Monday to Saturday, except the closed dates (the business docs
give office hours on Saturday). Close time is 17:00 Monday to Friday and 12:00 on Saturday. On a Sunday or a closed
date, "end of today" is 23:59:59.

### Safety group (first)

| ID | Rule | Unit test |
|---|---|---|
| S1 | An item is a safety item if one of these is true: Citedesk has the escalation reason `HEALTH_SAFETY` or the urgency `urgent` on it; Citebook has the flag or reason `EMERGENCY` on it; or a source safety-net pattern on it is a gas or carbon monoxide pattern. Deadline: `received_at` + 30 minutes. | One item for each trigger goes to the safety group; an item with urgency `high` only does not. |
| S2 | A safety item with a gas or carbon monoxide pattern gets the fixed line "Gas or CO report: confirm that the customer was told to call 911." | A gas item and a CO item each have the fixed line; a burst-pipe item does not. |

### Money group (second)

| ID | Rule | Unit test |
|---|---|---|
| M1 | A Citetally entry with a `DUPLICATE_SUSPECT` check that is not handled goes to "Act today", at any amount. Deadline: its due date, or none. | An unhandled duplicate of 1 cent goes in; a handled duplicate does not. |
| M2 | A Citetally entry that is not handled, with an `AMOUNT_OUTLIER` check and a total of 25000 cents or more, goes to "Act today" (A7, D-023). Deadline: its due date, or none. | 25000 cents goes in; 24999 cents does not; a handled entry of any amount does not. |
| M3 | A Citetally entry that is not handled and has a due date on or before tomorrow goes to "Act today". This includes overdue entries; an overdue entry (due before the brief date) has the "late" fact, and its sentence says "overdue" (BRIEF-97). An entry with no due date never matches this rule. Deadline: the due date at 17:00. | Due yesterday, today, and tomorrow go in; due in 2 days and no due date do not. |

"Handled" is defined in the data contract (Q-02). Other money items go to "Since yesterday" totals only.

### Deadline group (third)

| ID | Rule | Unit test |
|---|---|---|
| D1 | A Citedesk inquiry that is a safety item (S1) and has no reply more than 30 minutes after `received_at` is late (A6). It stays in the safety group, with the "late" fact. | 30 min 00 s is not late; 30 min 01 s is late. |
| D2 | Another Citedesk inquiry with no reply is late from the same clock time on the next business day after `received_at` (A6). Deadline: that time. | Received Wed 2026-11-25 10:00 (26 Nov is closed): not late at Fri 27 Nov 06:00; late at Fri 27 Nov 10:00 exactly; received Sat 28 Nov 09:00 is late from Mon 30 Nov 09:00. |
| D3 | A Citebook hold (`hold_expires_at`) or staff-queue action (`expires_at`) that is still open and expires at or before the end of today goes to "Act today". This includes an expiry before the as-of time. A later expiry is a schedule note. Deadline: the expiry. | Weekday: 17:00 goes in, 17:01 is a note. Saturday: 12:00 goes in, 12:01 is a note. Expiry at 05:00 today goes in, marked expired. On 2026-11-26, an expiry at 20:00 goes in. |

### Order and limits

| ID | Rule | Unit test |
|---|---|---|
| O1 | Groups in order: safety, money, deadline. | A mixed day gives the three groups in this order. |
| O2 | Inside a group, sort by: deadline (earliest first; no deadline last), then amount (largest first; no amount last), then `received_at` (oldest first), then source name and item ID (alphabetical). | Inputs: A (deadline 10:00, $50), B (deadline 10:00, $80), C (no deadline, $500), D (deadline 10:00, $80, older than B). Expected order: D, B, A, C. |
| O3 | Items from different sources are not matched or merged. | The same event in Citedesk and Citebook gives two items. |
| O4 | The limit in REQ-09. | See REQ-09. |

## 5. Will not have

- Sending email, text messages, or notifications.
- Any action on a booking, an inquiry, or an invoice.
- Live connections to the sister projects' servers.
- Real business data.
- Authentication and more than one user.
- A mobile app.
- Ranking by the model, or any check that depends on a model.

**Constraints** (charter Section 7): hosted-model spend limit $10, set in the provider console before the first hosted
call; only synthetic data goes to a hosted model; Python 3.13 on Windows 11, CI on Linux. The project documents
(charter Section 3, item 9) are tracked as Jira tasks, not as requirements.

## 6. Open questions for E2 (data contracts)

These do not change the rules above. D-021 and `docs/BACKEND_SCHEMA.md` answer them.

| ID | Question | Needed for |
|---|---|---|
| Q-01 | Which Citedesk field or status shows that an inquiry has a reply? | D1, D2 |
| Q-02 | Which Citetally statuses make an entry "handled" (for example `approved`, `exported`, `rejected`)? | M1, M3 |
| Q-03 | Is the `AMOUNT_OUTLIER` amount the entry total? | M2 |
| Q-04 | Which safety-net pattern names mean gas or carbon monoxide in Citedesk and in Citebook? | S1, S2 |

## 7. Details added to the charter

These details are not in charter v1.2. Approval of this document approves them.

1. Saturday is a business day; close time is 12:00 on Saturday; "end of today" on a Sunday or closed date is 23:59:59.
2. The boundaries: late means more than 30 minutes (D1); expiry at the close time counts as today (D3).
3. An expired but still open hold or action goes to "Act today" (D3). Overdue invoices go to "Act today" (M3).
4. A gas or carbon monoxide pattern makes an item a safety item (S1), as charter Section 3.1 requires.
5. The overflow line uses the singular for one item: "1 more item in the source tools".
6. "Today's schedule" overflow line: "N more jobs in Citebook".
7. The sort order inside a group, with no deadline and no amount last, and source name and item ID as the final key (O2).
8. The hosted provider and a basic print style are must-have (charter Section 3, items 6 and 7).
