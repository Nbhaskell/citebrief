# Jira Epic List: Citebrief (Owner's Daily Brief)

Use this list to set up the Jira board. Each epic has its stories (or tasks) and its acceptance criteria.

**Board setup**

- Project key: `BRIEF`
- Board type: Scrum, 1-week sprints
- Issue types: Epic, Story, Task, Bug
- Columns: To Do, In Progress, In Review, Done
- Labels: `eval`, `prompt`, `data`, `compliance`, `docs`
- Commit messages start with the Jira key, for example `BRIEF-12: add deadline rule`.

**Story size:** Use story points 1, 2, 3, 5, or 8. Split any story larger than 8.

---

## E0. Project setup and governance (Sprint 1)

**Goal:** Set up the tools and documents used for the full project.

| Story | Type | Points |
|---|---|---|
| Create the Jira project, board, and first sprint | Task | 1 |
| Create the GitHub repo with LICENSE, SECURITY.md, `.gitignore`, and `.env.example` | Task | 1 |
| Add `CHARTER.md`, `RAID.md`, `DECISIONS.md`, and a `status/` folder | Task | 1 |
| Write the repo `CLAUDE.md`: design rules, test command, Jira key in commits | Task | 2 |
| Set up CI on GitHub Actions: tests on every push, no model needed | Task | 2 |
| Write the weekly status-report template (below) | Task | 1 |

**Acceptance criteria**

- The board shows Sprint 1 with all Sprint 1 stories.
- CI passes on an empty test.
- The RAID log has the risks, assumptions, and dependencies from the charter.

**Weekly status-report template** (`status/YYYY-MM-DD.md`)

```markdown
# Status: week of YYYY-MM-DD

**Overall:** Green / Yellow / Red, with one sentence why.

**Done this week:** BRIEF-xx, BRIEF-xx
**Next week:** BRIEF-xx, BRIEF-xx

**Evaluation:** Last run, set, result against target. Next run date.
**Prompt changes:** Version, what changed, measured effect.
**Data readiness:** Sources ready / not ready.
**Compliance:** Items open / closed.

**RAID changes:** New or closed risks, issues, decisions.
**Help needed:** None / item.
```

---

## E1. Discovery and requirements (Sprint 1)

**Goal:** Write down what the simulated owner needs, before any code.

| Story | Type | Points |
|---|---|---|
| Write the client brief: the owner, the business, the morning routine, the current pain | Story | 2 |
| List what the owner checks each morning, and the time it takes today (assumption, labeled) | Story | 1 |
| Write the requirements document: must have, should have, will not have | Story | 3 |
| Define the brief sections: "Act today", "Today's schedule", "Since yesterday" | Story | 2 |
| Write the ranking rules in plain words: safety, then money, then deadlines | Story | 2 |
| Get the charter and requirements "approved" (record the decision in DECISIONS.md) | Task | 1 |

**Acceptance criteria**

- Each requirement has an ID (REQ-01, REQ-02, and so on) and a test idea.
- The ranking rules are written so that a unit test can check each rule.

---

## E2. Data contracts and synthetic data (Sprint 1)

**Goal:** Define the input data, and make the test days with planted problems.

| Story | Type | Points |
|---|---|---|
| Write the data contract (JSON schema) for Citedesk inquiries | Story | 2 |
| Write the data contract for Citebook bookings, holds, and the staff queue | Story | 2 |
| Write the data contract for Citetally invoices and checks | Story | 2 |
| Take read-only snapshots of each project's database into `fixtures/` (Citetally: also its CSV export) (D-007) | Task | 3 |
| Build a generator for invented business days | Story | 5 |
| Add planted problems: late emergency, late non-emergency reply, gas or CO report, expiring hold, duplicate invoice, unusual expense, invoice due today or tomorrow, missing source, injection text (each type 3 or more times per set, D-014) | Story | 3 |
| Add quiet days with no urgent items, and 2 or more closed days per set | Story | 1 |
| Write the data inventory: each field, its source, and if it is personal data | Task | 2 |

**Acceptance criteria**

- Each fixture file passes schema validation in a test.
- Each generated day records its planted problems in a separate label file (the "answer key").
- No real names, addresses, or phone numbers. A check script confirms this.

---

## E3. Source connectors (Sprint 2)

**Goal:** Read each source into one common item format.

| Story | Type | Points |
|---|---|---|
| Define the common `BriefItem` model: source, type, time, amount, deadline, link | Story | 2 |
| Citedesk connector: new inquiries, escalations, late replies | Story | 3 |
| Citebook connector: today's jobs, open slots, holds that expire, staff queue | Story | 3 |
| Citetally connector: invoices to approve, duplicates, unusual amounts | Story | 3 |
| Business-rules connector: office hours and closed dates from the Kestrel Hollow documents (`citedesk/universe/`); reply times from config (A6) | Story | 2 |
| Handle a missing or broken source: the brief says which source is missing | Story | 2 |

**Acceptance criteria**

- Each connector has unit tests on its fixture.
- A missing source does not stop the brief. The brief shows a clear line about it.

---

## E4. Compute and ranking engine (Sprint 2)

**Goal:** Do all arithmetic and all priority decisions in code.

| Story | Type | Points |
|---|---|---|
| Compute counts, totals, and averages per day, in integer cents | Story | 3 |
| Compute deadlines and time left (holds, reply-time rules) | Story | 2 |
| Implement the ranking rules from E1, one function for each rule | Story | 3 |
| Select the items for "Act today", maximum 5, safety items exempt, overflow line (D-011) | Story | 2 |
| Detect a quiet day | Story | 1 |

**Acceptance criteria**

- Each ranking rule has a unit test.
- A brief built with no model (a fixed text template) shows all planted urgent items on the development days.

---

## E5. Brief writer (Sprint 3)

**Goal:** Use a model to write short, clear sentences from the ranked items only.

| Story | Type | Points |
|---|---|---|
| Define the `ModelProvider` interface (reuse the Citetally approach) | Story | 2 |
| Local provider: Ollama `qwen3:8b` | Story | 2 |
| Hosted provider, with the API key from `.env` and a response cache; choose the hosted model from current prices and record it in DECISIONS.md (D-015) | Story | 3 |
| Write prompt version 1: items in, sentences out, a source link for each sentence | Story | 3 |
| Put source text inside marked data blocks (prompt-injection defense) | Story | 2 |
| Record the prompt version, the model, and the settings with each brief | Task | 1 |

**Acceptance criteria**

- The same pipeline runs with either provider, controlled by one setting.
- The hosted provider is off by default.
- Each prompt change is a Jira ticket with the label `prompt`.

---

## E6. Checks and guardrails (Sprint 3)

**Goal:** Stop wrong text before the owner sees it.

| Story | Type | Points |
|---|---|---|
| Check that each number in the brief matches the computed data | Story | 3 |
| Check that each date and time matches the data | Story | 2 |
| Check that each link points to a real item | Story | 1 |
| Check that the brief includes every "Act today" item | Story | 2 |
| Check for invented urgency (an urgent word on an item that is not urgent) | Story | 2 |
| On failure: one retry, then fixed template text for each failed sentence, with a visible warning (D-013) | Story | 2 |
| Quiet day: show fixed text from code ("Nothing needs action today") | Story | 1 |

**Acceptance criteria**

- A red-team test file holds wrong sentences that the checks must stop, and correct sentences that they must allow.
- No check depends on a model.

---

## E7. Evaluation (Sprints 4 and 5)

**Goal:** Measure the brief honestly, on data that was not used for tuning.

| Story | Type | Points |
|---|---|---|
| Write the evaluation plan: metrics, targets, sets, number of passes | Task | 2 |
| Build the scoring script: compare each brief with the answer key | Story | 3 |
| Run the development set; record the results and the misses | Task | 2 |
| Compare the local model and the hosted model on the development set | Task | 2 |
| Have a separate Claude session write the sealed set; seal it with a hash | Task | 3 |
| Run the sealed set once, with the number of passes declared first | Task | 2 |
| Write the evaluation report, including "What the numbers do not say" | Task | 3 |
| Optional: add a CiteCheck adapter for the brief (dropped 2026-11-30, D-041) | Story | 5 |

**Acceptance criteria**

- The report shows each metric from the charter against its target.
- The sealed set is run once only. Changes after the run are labeled development results.

---

## E8. Web page and delivery (Sprint 5)

**Goal:** Show the brief in a form that the owner can read quickly.

| Story | Type | Points |
|---|---|---|
| Brief page: three sections, source links, warning banner | Story | 3 |
| Print style for the page | Story | 1 |
| Page for a past brief (choose the date) | Story | 2 |
| Accessibility check: keyboard use, contrast, 360 px width | Task | 2 |

**Acceptance criteria**

- The page shows no button that sends a message or changes data.
- The page passes the accessibility check.

---

## E9. Compliance and security review (Sprint 5)

**Goal:** Review privacy and security before go-live.

| Story | Type | Points |
|---|---|---|
| Write down exactly which data goes to the hosted model | Task | 1 |
| Read the hosted provider's data-use terms and record the result | Task | 1 |
| Logs hold IDs and codes only, not text; add a test | Story | 2 |
| Run `pip-audit` and `npm audit`; record the results with the date | Task | 1 |
| Complete the pre-publish checklist (secrets, personal data, license, claims vs evidence) | Task | 2 |

**Acceptance criteria**

- The compliance checklist is in `docs/COMPLIANCE.md`, with each item closed or explained.
- No API key or secret is in the git history.

---

## E10. Go-live, documentation, and training (Sprint 6)

**Goal:** Launch the project as if for a real client.

| Story | Type | Points |
|---|---|---|
| Write the README: problem, how it works, results, limits, how to run it | Task | 3 |
| Write a one-page user guide for the owner | Task | 2 |
| Write the go-live checklist and complete it | Task | 1 |
| Record a short demo (about 60 seconds) with demo data | Task | 2 |
| Make the repo public and link it from the other Cite projects | Task | 1 |

**Acceptance criteria**

- A new person can run the project from the README on Windows 11.
- The demo shows one normal day, one day with a blocked wrong number, and one quiet day.

---

## E11. Retrospective and portfolio (Sprint 6)

**Goal:** Record lessons learned and portfolio material.

| Story | Type | Points |
|---|---|---|
| Write the retrospective: what went well, what did not, what to change | Task | 2 |
| Compare the plan (charter dates) with the real dates; explain the differences | Task | 1 |
| Write 3 resume bullets from the measured results | Task | 1 |
| Write a short case study for interviews: problem, approach, results, limits | Task | 2 |

**Acceptance criteria**

- Each resume bullet uses a number from the evaluation report.
- The case study names the Jira board, the RAID log, and the status reports.

---

## Totals

| Epic | Sprint | Stories | Points |
|---|---|---|---|
| E0 Setup and governance | 1 | 6 | 8 |
| E1 Discovery and requirements | 1 | 6 | 11 |
| E2 Data contracts and synthetic data | 1 | 8 | 20 |
| E3 Source connectors | 2 | 6 | 15 |
| E4 Compute and ranking | 2 | 5 | 11 |
| E5 Brief writer | 3 | 6 | 13 |
| E6 Checks and guardrails | 3 | 7 | 13 |
| E7 Evaluation | 4–5 | 8 | 22 |
| E8 Web page | 5 | 4 | 8 |
| E9 Compliance | 5 | 5 | 7 |
| E10 Go-live | 6 | 5 | 9 |
| E11 Retrospective | 6 | 4 | 6 |
| **Total** | | **70** | **143** |

Sprint 1 has the most points (39). After Sprint 1, compare the completed points with the plan, then adjust the later sprints. That comparison is the first measured velocity.
