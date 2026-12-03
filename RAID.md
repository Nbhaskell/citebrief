# RAID Log: Citebrief

Risks, assumptions, issues, and dependencies. Source: charter Sections 8 and 10, version 1.1.
Update this log each week. Record each change in the weekly status report.

In this log, "owner" means the simulated business owner only. The "Lead" column shows the project role that is
responsible for the item.

**Last review:** 2026-12-03 (after BRIEF-104 and BRIEF-105; R3 and R9 updated). Earlier review: 2026-12-01 (project
close; go-live 2026-12-01). The risks that stay open are known limits of the published project, not open work.

## Risks

| ID | Risk | Impact | Likelihood | Response | Lead | Status |
|---|---|---|---|---|---|---|
| R1 | The brief misses an urgent item. | High | Medium | Safety and deadline rules in code, with unit tests; planted items in every test day | PM | Open |
| R2 | Too many false alarms. The owner stops reading. | High | Medium | Measure false alarms per brief; tune rules on the development set only | PM | Open |
| R3 | The model writes a number or date that is not in the data. | High | Medium | Code check on every number, date, and link; one retry, then fixed template text and a warning (D-013). Development set: 21 of 21. Sealed set: the checks pass all, but a reading found 1 wrong deadline in 99 local sentences (today's date joined to the item's time), which the date check did not catch. Fixed after the run (BRIEF-87): the check pairs a date with the time after it; on all 201 recorded sentences it stops that one and no other. On 2026-12-03 the check also pairs a time written before its date ("5 p.m. today"), and an edge-date set tests due dates up to 120 days back and across the year boundary: every target met with no model and with `qwen3:8b` (BRIEF-105, D-051) | PM | Open |
| R4 | Hosted-model cost goes over the limit. | Medium | Low | Spend limit in the provider console; cache responses; local model by default. Limit $5 set on 2026-11-24 (D-031); first call about $0.0003 | PM | Open |
| R5 | Holidays reduce the time in Sprints 5 and 6. | Medium | High | Put stretch work last; keep the sealed run in Sprint 5; buffer week 4 – 10 Jan (D-017) | PM | Closed 2026-12-01: all work ended on 2026-12-01, before the holidays; the buffer week was not needed |
| R6 | Text in a source (for example, an inquiry) contains instructions to the model. | Medium | Medium | Mark source text as data; test with planted injection text. Done: 33 red-team cases (`tests/redteam.jsonl`) and a planted-text log test (`tests/test_log.py`) | PM | Open |
| R7 | The sister projects use different emergency lists (Citedesk counts electrical; Citebook counts uncontrolled leaks). The union rule can add false alarms. | Medium | Medium | Union of source flags so no flagged item is missed (D-008); measure false alarms per source in E7 | PM | Open |
| R8 | The Atlassian connector uses the V1 endpoint, which Atlassian removes on 2027-03-01. | Low | Low | The project ends on 2027-01-10; move the connector to `https://mcp.atlassian.com/v2/mcp` if the board is used after that date | PM | Closed 2026-12-01: the project ended on 2026-12-01; the board is not used after that |
| R9 | The local model copies people's names from source text, and sometimes gives a passed date as "due by". The E6 checks do not look for names. | Medium | High | Prompt v1 forbids both (D-025); E7 measures them on the development set: 2 of 21 local sentences give a passed date as current, 0 of 21 hosted (BRIEF-60); sealed set: local gives a passed date as current in all 3 passes on one item and writes "it has been resolved" once, hosted 0 passed dates but adds advice; a prompt change is a ticket with the label `prompt`. On 2026-12-01 the development run with `brief_v3` and `brief_v4` wrote one customer name ("A customer named …") that `brief_v2` did not write on the same day; the name is synthetic, no check stops it, and no metric counts it (`docs/EVAL_REPORT.md`). On 2026-12-03 two checks were added (BRIEF-104, D-050): `COPIED_NAME` (names that the source text introduces, and email addresses) and `PASSED_AS_CURRENT` ("is due by" a past date). On the 233 saved model sentences they stop 3 names and 5 passed dates, and no correct sentence. Still open: a name with no cue in the source text, a passed date in other words, and false claims such as "it has been resolved" | PM | Open |
| R10 | The hosted API key expires on 2026-12-24, before the project ends on 2027-01-10. Hosted runs after that date fail. | Low | High | The local model is the default and the evaluation is done; renew the key before 2026-12-24 only if a hosted run is needed after that date | PM | Closed 2026-12-01: no hosted run is planned; hosted runs stop when the key expires on 2026-12-24 |
| R12 | A prompt or facts change makes the brief worse on live data while every development metric still passes. | Medium | Medium | Read a live brief after each prompt change, not only the development report. Found on 2026-12-01: with `brief_v3` the four-app demo brief named raw check codes ("UNKNOWN_VENDOR"); the development set had none. Fixed by plain-word facts and the `RAW_CODE` check (BRIEF-103, D-047) | PM | Open |
| R11 | The copies of the design system in Citetally, Citedesk, and Citebook drift from the source in Citebrief. | Low | Medium | Copy `design/cite-tokens.css` and `DESIGN.md` unchanged; change a value in Citebrief first (D-034); the contrast test in Citebrief checks both themes. On 2026-11-27 all three copies are the same as v1.1.2 | PM | Open |

## Assumptions

| ID | Assumption | How to test | Status |
|---|---|---|---|
| A1 | The Citebrief data contract fits the data formats of Citedesk, Citebook, and Citetally on the date of the fixture snapshot. | Read-only snapshots in `fixtures/`; schema validation test on each fixture (E2) | Confirmed for the snapshots of the fixture date (`tests/test_snapshots.py`) |
| A2 | An owner wants one short brief each morning, not alerts during the day. | Not testable with synthetic data; the README states this limit (D-016) | Accepted |
| A3 | 300 words is short enough to read in 2 minutes. | Word count on every evaluation brief (E7) | Confirmed: highest prose words 149 (local), 251 (hosted), 109 (no model) on the sealed set, all under 300 |
| A4 | Ranking rules in code are good enough. The model is not necessary for ranking. | No-model brief shows all planted urgent items on the development days (E4) | Confirmed: no-model brief shows 21 of 21 (development) and 33 of 33 (sealed) planted urgent items, 0 false alarms |
| A5 | The hosted-model cost for this project is small, because the model only writes the final sentences. | Record cost per evaluation run (E7) | Confirmed: all hosted calls in the evaluation cost $0.0073 in all (limit $5), `docs/EVAL_REPORT.md` Section 1 |
| A6 | An emergency inquiry with no reply after 30 minutes is late; another inquiry with no reply after 1 business day is late. | Values in config; measure false alarms and misses on the development set (E7) (D-010) | Holds on the development and sealed sets: 0 misses, 0 false alarms |
| A7 | An `AMOUNT_OUTLIER` of $250 or more needs action today. | Tune on the development set only (E4, E7) (D-009) | Holds on the development and sealed sets: 0 misses, 0 false alarms |

## Issues

| ID | Issue | Impact | Action | Lead | Status |
|---|---|---|---|---|---|
| I1 | The hosted-model spend limit in charter Section 7 has no amount. | Medium | Limit set to $10 (D-015); set it in the provider console before the first hosted call (E5) | PM | Closed |

## Dependencies

| ID | Dependency | Needed for | Response | Status |
|---|---|---|---|---|
| DP1 | Citedesk data format (SQLite database) | E3 | Read-only snapshot in `fixtures/snapshots/` | Closed |
| DP2 | Citebook data format (SQLite database) | E3 | Read-only snapshot in `fixtures/snapshots/` | Closed |
| DP3 | Citetally data format (SQLite database and CSV export) | E3 | Read-only snapshot and CSV export in `fixtures/snapshots/` | Closed |
| DP4 | Kestrel Hollow business documents in `citedesk/universe/` (Citebook has the same copy) | E3 | Copy of the documents in `fixtures/business/` (D-007) | Closed |
| DP5 | Hosted-model account and API key | E5 | Create the account in Sprint 1; never commit the key. Key in `.env` (not committed), expires 2026-12-24; limit set; first call passed (BRIEF-44) | Closed |
| DP6 | Jira account and board | E0 | Board `BRIEF` created 2026-11-23, with 12 epics, 70 stories and tasks, and Sprint 1 | Closed |
