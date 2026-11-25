# Project Charter: Citebrief (Owner's Daily Brief)

| | |
|---|---|
| **Working name** | Citebrief |
| **Project manager and builder** | Project lead |
| **Client (simulated)** | The owner of Kestrel Hollow Plumbing, the invented business used in Citedesk and Citebook |
| **Charter version** | 1.2, 23 November 2026 |
| **Status** | Approved, 23 November 2026 (D-016). Dates changed in v1.2 (D-017). |

**Version history**

- 1.0, 23 November 2026: first draft.
- 1.1, 23 November 2026: changes from the charter review (D-006 to D-016). Sources and DP4 corrected, ranking rules
  added (Section 3.1), targets and evaluation sets made exact, failed-check fallback changed, spend limit set.
- 1.2, 23 November 2026: Sprint 1 starts on 23 November; all sprints move 1 week earlier, and 4 – 10 January
  becomes a buffer week (D-017).

> **Demo data only.** The business, its customers, its bookings, and its invoices are invented. No real business data goes into this project.

---

## 1. Problem

The owner of a small service business starts each day without one clear view of the work. Urgent items are in different places:

- Emergencies and late replies are in the inquiry queue (Citedesk).
- Booking holds that expire are in the staff queue (Citebook).
- Duplicate or unusual invoices are in the review desk (Citetally).

The owner must open each tool to find what is urgent. A missed item, for example an emergency with no reply, can cost money or cause harm.

## 2. Goal

Give the owner a short morning report that answers one question: **"What needs my attention today?"**

The owner reads the brief in 2 minutes or less. Each item links to its source. The brief takes no action.

## 3. Scope

### In scope

1. Read fixed data from Citedesk, Citebook, and Citetally, plus business rules from the Kestrel Hollow documents in
   `citedesk/universe/`. Citebrief defines its own data contract. Fixtures come from read-only snapshots of the sister
   databases (Citetally also has a CSV export) and from the day generator.
2. Compute all counts, totals, averages, and deadlines in code.
3. Rank items with code rules: safety first, then money, then deadlines (Section 3.1).
4. Write the brief with a language model, from the ranked items only.
5. Check every number, date, and link in code before the owner sees the brief. If a sentence fails after one retry,
   code replaces it with the fixed template text for that item, and the page shows a warning banner.
6. Show the brief as a web page that the owner can print.
7. Support a local model (Ollama, `qwen3:8b`) and a hosted model behind one `ModelProvider` interface. Measure both.
8. Evaluate on invented business days with planted problems, including a sealed set.
9. Write the project documents: RAID log, weekly status reports, evaluation report, compliance checklist, go-live checklist, user guide, and retrospective.

### 3.1 Brief rules

**Clock.** The brief is built at a fixed as-of time: 06:00, America/Los_Angeles. Code never reads the real clock in
the pipeline. "Today" is the as-of time to the end of today's office hours. "Since yesterday" is the previous 24 hours.
The brief is built every day. On a closed day, the schedule section says "Closed today" (fixed text from code).

**Safety rule.** An item is a safety item if any source marks it: Citedesk reason `HEALTH_SAFETY` or urgency
`urgent`, or Citebook flag or reason `EMERGENCY`. A gas or carbon monoxide report is a safety item, with a fixed line:
"Gas or CO report: confirm that the customer was told to call 911."

**Money rule.** An item goes to "Act today" if one of these is true:
- A Citetally `DUPLICATE_SUSPECT` invoice is not approved (any amount).
- A Citetally `AMOUNT_OUTLIER` is $250 or more (assumption A7).
- An invoice is due today or tomorrow. An invoice with no due date gets no deadline rank.

Other money items go to "Since yesterday".

**Deadline rule.** An item goes to "Act today" if one of these is true:
- An emergency inquiry has no reply after 30 minutes.
- Another inquiry has no reply after 1 business day (assumption A6).
- A Citebook hold or staff-queue action expires before the end of today's office hours.

Holds and actions that expire later are notes in "Today's schedule".

**Order.** Safety, then money, then deadlines. Inside a group: earliest deadline, then larger amount, then oldest
`received_at`. Items from different sources are not matched or merged.

**Limits.**
- "Act today" shows a maximum of 5 items. Safety items do not count toward this maximum. If there are more items,
  code writes the line "N more items in the source tools".
- "Today's schedule" is a table from code, with a maximum of 10 rows.

**Since yesterday.** Counts and totals from code only. If a source has `INJECTION_SUSPECTED` or `SUSPICIOUS_TEXT`, a
fixed line names the item ID. The brief never quotes source text.

**Links.** Each link is built from a base URL for its source in config. The link check confirms that the item ID
exists in the loaded data.

**Missing source.** The brief names each missing source. If the loaded sources show nothing urgent, the fixed text is
"Nothing urgent in the sources that loaded. <Source> data is missing." This day does not count as a quiet day.

### Out of scope

- Sending email, text messages, or notifications. The brief is shown only.
- Any action on a booking, an inquiry, or an invoice.
- Live connections to the other projects' running servers. (Possible later. See Section 10.)
- Real business data.
- Authentication and multiple users.
- Mobile app.

## 4. Deliverables

| # | Deliverable | Phase |
|---|---|---|
| D1 | Simulated client brief and requirements document | Discovery |
| D2 | Data contract for each source (input schemas) | Data readiness |
| D3 | Synthetic business days with planted problems | Data readiness |
| D4 | Working brief pipeline: collect, compute, rank, write, check | Build |
| D5 | Web page that shows the brief | Build |
| D6 | Evaluation report: development set and sealed set | Evaluation |
| D7 | Compliance and security checklist | Compliance |
| D8 | README, user guide, demo recording, go-live checklist | Go-live |
| D9 | Retrospective and resume bullets | Close |
| D10 | RAID log and weekly status reports (all project) | All |

## 5. Success metrics

These targets are approved (charter v1.1). Measure them on the sealed set, not on the tuning set.

| Metric | Target |
|---|---|
| Planted urgent items shown in "Act today" | 100% |
| Planted safety items shown first | 100% |
| Numbers and dates in the brief that match the source data | 100% after checks |
| False alarms ("Act today" items with no real problem) | 1 or fewer for each brief, on average |
| Quiet days where the brief correctly says that nothing needs action | 90% or more |
| Time to read the brief | 2 minutes or less (estimate from word count: 300 words or fewer in the prose sections, "Act today" and "Since yesterday") |
| Hosted-model cost for the full evaluation | Less than the spend limit in Section 7 |

The evaluation report also shows these numbers. They are measurements, not targets:

- The highest number of false alarms in one brief, and the false alarms on quiet days.
- First-pass accuracy for each model: the sentences that pass the checks with no retry and no fallback.
- The total word count of the page, including the schedule table.

**Evaluation sets**

| Set | Days | Quiet days | Closed days |
|---|---|---|---|
| Development | 30 | 10 | 2 or more |
| Sealed | 20 | 10 | 2 or more |

Each planted problem type appears 3 or more times in each set.

If the project does not reach a target, the README reports the real number and the reason, as in the other Cite projects.

## 6. Stakeholders and roles

| Role | Who | Responsibility |
|---|---|---|
| Client (simulated) | Owner of Kestrel Hollow Plumbing | Gives requirements (written by the project lead in D1), approves scope |
| Project manager | Project lead | Plan, Jira board, RAID log, status reports, decisions |
| Builder | Project lead, with Claude Code as the coding agent | Code, tests, documentation |
| Test-set author | A separate Claude session that does not see the code or prompts | Writes the sealed evaluation set |
| Reviewer | Project lead | Reads every brief in the review trial |

## 7. Constraints

- **Cost:** Hosted-model spend limit of **$10** for the whole project. Set the limit in the provider's console before the first hosted call. The hosted model is chosen in E5, from current prices.
- **Platform:** Windows 11, PowerShell, Python 3.13. CI runs on Linux.
- **Hardware:** RTX 3080 (10 GB VRAM) for the local model.
- **Data:** Synthetic data only. Only synthetic data goes to a hosted model.
- **Design rule:** The model writes sentences only. Code does the arithmetic, the ranking, and the checks.
- **Time:** Six 1-week sprints. See Section 9.

## 8. Assumptions

- A1. The Citebrief data contract fits the data formats of Citedesk, Citebook, and Citetally on the date of the
  fixture snapshot. (Fixed snapshots protect against later changes.)
- A2. An owner wants one short brief each morning, not alerts during the day. (Accepted. Synthetic data cannot test
  this, and the README says so.)
- A3. 300 words is short enough to read in 2 minutes.
- A4. Ranking rules in code are good enough. The model is not necessary for ranking.
- A5. The hosted-model cost for this project is small, because the model only writes the final sentences.
- A6. An emergency inquiry with no reply after 30 minutes is late. Another inquiry with no reply after 1 business day
  is late. (The business documents give no reply time. The values are in config.)
- A7. An `AMOUNT_OUTLIER` of $250 or more needs action today. (Tune on the development set only.)

Each assumption goes in the RAID log. Test each one when possible.

## 9. Milestones

| Sprint | Dates | Epics | Milestone |
|---|---|---|---|
| 1 | 23 – 29 Nov 2026 | E0, E1, E2 | Requirements approved; data contracts and synthetic days ready |
| 2 | 30 Nov – 6 Dec | E3, E4 | Sources read and items ranked, with no model |
| 3 | 7 – 13 Dec | E5, E6 | First full brief, with checks |
| 4 | 14 – 20 Dec | E7 | Development evaluation complete; sealed set written |
| 5 | 21 – 27 Dec | E7, E8, E9 | Sealed run complete; compliance review complete |
| 6 | 28 Dec 2026 – 3 Jan 2027 | E10, E11 | Go-live: public repo, demo, retrospective |
| Buffer | 4 – 10 Jan 2027 | None | Time for slips; go-live no later than 10 Jan 2027 |

Sprints 5 and 6 include holidays. This is a risk in the RAID log (R5). The buffer week takes slips from those sprints.

## 10. Initial RAID log

Move this table to `RAID.md` in the repo on day 1. Update it each week.

### Risks

| ID | Risk | Impact | Likelihood | Response | Lead |
|---|---|---|---|---|---|
| R1 | The brief misses an urgent item. | High | Medium | Safety and deadline rules in code, with unit tests; planted items in every test day | PM |
| R2 | Too many false alarms. The owner stops reading. | High | Medium | Measure false alarms per brief; tune rules on the development set only | PM |
| R3 | The model writes a number or date that is not in the data. | High | Medium | Code check on every number, date, and link; one retry, then fixed template text and a warning | PM |
| R4 | Hosted-model cost goes over the limit. | Medium | Low | Spend limit in the provider console; cache responses; local model by default | PM |
| R5 | Holidays reduce the time in Sprints 5 and 6. | Medium | High | Put stretch work last; keep the sealed run in Sprint 5; buffer week 4 – 10 Jan | PM |
| R6 | Text in a source (for example, an inquiry) contains instructions to the model. | Medium | Medium | Mark source text as data; test with planted injection text | PM |

### Assumptions

See Section 8 (A1 to A7).

### Issues

None at the start. (`RAID.md` is the live log.)

### Dependencies

| ID | Dependency | Needed for | Response |
|---|---|---|---|
| DP1 | Citedesk data format (SQLite database) | E3 | Read-only snapshot in `fixtures/` |
| DP2 | Citebook data format (SQLite database) | E3 | Read-only snapshot in `fixtures/` |
| DP3 | Citetally data format (SQLite database and CSV export) | E3 | Read-only snapshot in `fixtures/` |
| DP4 | Kestrel Hollow business documents in `citedesk/universe/` (Citebook has the same copy) | E3 | Copy of the documents |
| DP5 | Hosted-model account and API key | E5 | Create the account in Sprint 1; never commit the key |
| DP6 | Jira account and board | E0 | Create in Sprint 1 |

## 11. Communication

- **Weekly status report:** Each Friday, in `status/YYYY-MM-DD.md`. Use `status/TEMPLATE.md` (from E0).
- **Decisions:** Each decision goes in `DECISIONS.md` with an ID (D-001, D-002, and so on).
- **Jira:** One board, 1-week sprints. Each commit message starts with the Jira key, for example `BRIEF-12: add deadline rule`.

## 12. Definition of done (for the project)

- All sealed-set results are in the evaluation report, including targets that the project did not reach.
- The repo is public, with CI that passes, a README, a demo recording, and the pre-publish checklist complete.
- The retrospective is written.
- The RAID log has no open high-impact items without a response.

## 13. Approval

| Role | Name | Date |
|---|---|---|
| Client (simulated) | Owner of Kestrel Hollow Plumbing (simulated) | 23 November 2026 |
| Project manager | Project lead | 23 November 2026 |
