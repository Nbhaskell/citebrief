# Retrospective

Final, 2026-12-01 (BRIEF-83, BRIEF-84), written after go-live on the same day. First draft 2026-11-25. Sources: git
log (84 commits, 23 Nov to 1 Dec), Jira project BRIEF, `RAID.md`, `DECISIONS.md` (D-001 to D-048), `status/`,
`docs/GO_LIVE.md`, and `docs/EVAL_REPORT.md` v1.0.

**Result in one line:** Citebrief went public on 2026-12-01, on day 9 of the project and 40 days before the latest
date (10 Jan 2027). The sealed results stay as measured on 24 Nov; every later change is a development result.

## 1. What went well

- **Rules in code, sentences from the model.** The no-model brief found every planted urgent item on both sets (21 of
  21 development, 33 of 33 sealed). The ranking does not depend on the model (A4), so a model failure cannot hide an
  item; at worst it changes the words.
- **A real sealed set.** A separate session wrote the 20 sealed days from the data contract only. The set was hashed
  before the run, run once at a frozen commit (`3e0e22a`), and the hash matched at the run. The declared passes
  (local 3, hosted 1, no model 1) were not changed after the results.
- **Honest reporting.** The sealed run found a wrong deadline that the checks passed. The report, the README, the
  RAID log (R3), and the case study state the miss. The fix (BRIEF-87) is labeled a development result, and the
  sealed numbers stay as measured. The cost target (less than $10) also stayed as declared, with the stricter $5
  console limit noted beside it (D-031).
- **Small risk from the hosted model.** All hosted calls in the project cost $0.0073. The hosted model is off by
  default, turned on per command, and the key is only in `.env`.
- **The safety net worked on live data.** In the four-app demo (D-039), the date check stopped all 5 invoice
  sentences twice. The page used the fixed template text and showed the warning, so no wrong date reached the reader.
  The cause was a fault in the check, not in the model (BRIEF-96), but the fallback behaved as designed.
- **Live snapshots without changes to the sister apps.** `python -m citebrief live` reads the three sister databases
  read-only (D-038). The four-app demo ran with 0 changed files in the sister repositories.
- **An early pre-check made the go-live day short.** Go-live items 1, 10, and 11 had a pre-check on 25 Nov. On the
  go-live day the same checks found no new FAIL, and a fresh clone from the public repository built a brief, so the
  repository went public on the same day that the last recording was made.
- **Decisions in writing.** Each choice that the charter does not cover has a D-number (D-016 to D-048). Two
  documents that disagreed (the Sprint 1 end date: Jira 30 Nov, charter 29 Nov) were found and corrected, not
  silently picked.

## 2. What did not go well

- **The metric scored its own blind spot as a pass.** The "numbers and dates match" metric uses the same checks as
  the pipeline. The date check tested a date and a time one by one, and the code named this limit, but no test
  joined today's date to an item's time. Only a reading of every sentence found the miss.
- **The development set was too easy.** No development day has more than 2 items. The limit of 5 items and the
  overflow line were tested on one sealed day only (2027-01-08, 9 items).
- **Advice is not measured.** Passed dates given as current (R9), one false "it has been resolved", and hosted advice
  not in the data were found only by reading. The reading was one review with no second reviewer. Since 2026-12-03 a
  code check stops a passed date given as current ("is due by" a past date) and a copied name (BRIEF-104, D-050);
  the other faults are still found only by reading.
- **The local model is not stable.** With temperature 0 and seed 0, pass 1 differs from passes 2 and 3 in 19 of 33
  sentences. One pass does not show what the model writes on a given day.
- **Commits and Jira moves were batched.** Some commits cover several stories (for example BRIEF-29 with BRIEF-30 to
  BRIEF-34), against the rule "one commit per task". Many Jira tasks moved to Done in the same minute, so Jira times
  show the batch update, not the work. The git log is the better record of when work was done.
- **Synthetic days missed two faults that live data found.** In every development and sealed day, the due dates are
  near the brief date. The four-app demo used Citetally invoices that were due 8 months earlier. This found two
  faults: the parser gave a date with no year the nearest year, so a past due date read as next year (BRIEF-96), and
  the facts gave the same "due by the deadline" reason for an overdue invoice (BRIEF-97). Neither the 50 generated
  days nor the red-team cases had a due date more than a few days in the past. An edge-date set with due dates up to
  120 days back and across the year boundary was added on 2026-12-03 (BRIEF-105, D-051).
- **Scope grew after the build.** The brief page layout and a shared design system for the four Cite apps (BRIEF-88
  to BRIEF-92, D-033 to D-037) were not in the charter. They were recorded as decisions, but they added work and a
  new risk: copies of the design system can drift (RAID R11).
- **A prompt change passed the development set and failed on live data.** The change to 12-hour times (`brief_v3`,
  BRIEF-101) met every development target. On the four-app demo data, the local model then copied raw check codes
  ("UNKNOWN_VENDOR and TOTAL_MATCH") into invoice sentences, and no check stopped them. Only a reading of the live
  brief found this; `brief_v4` fixed it (BRIEF-103, D-047). The same runs wrote a customer name that `brief_v2` did
  not, and no check looked for names (RAID R9). A name check was added on 2026-12-03 (BRIEF-104, D-050).
- **Small documentation drift was found only by a fresh clone.** The README `.env` example still had a link address
  from an early version (`127.0.0.1:8002/documents/`). No check reads the README against `.env.example`.
- **The approvals are simulated.** The charter and the requirements were "approved" by a recorded decision (D-018),
  not by a separate person. The business is invented, so no real owner reviewed the brief.

## 3. What to change next time

1. **Test each check against its known limits before the sealed run.** Where code names a limit, add a red-team case
   that hits it. BRIEF-87 added three such cases after the run; they belong before it.
2. **Read a sample of development sentences by hand before the sealed run,** and score that reading as its own
   metric, apart from the code checks.
3. **Make the development set as hard as the sealed set.** Include days above the item limit and days with several
   items from each source.
4. **Add a score for advice** (an item's action against the rule's action) to the review trial, with a second
   reviewer for a sample.
5. **One commit per task and one Jira move per task, at the time of the work.**
6. **Plan from measured velocity, not from points alone** (Section 4).
7. **Run the whole chain with live source data before the sealed run.** A live snapshot of the real sister apps finds
   faults that generated days do not, such as old due dates and vendor-name variants.
8. **Generate edge dates on purpose:** dates months in the past, dates in the next year, and year boundaries.
9. **Read a live brief after each prompt change,** not only the development report. Give the model no raw codes or
   field values that it can copy; give it words from code (RAID R12).
10. **Run the pre-publish checks early, then again on the go-live day.** The early run moves the fixes out of the
    go-live day; the second run proves that nothing new came in.

## 4. Plan and real dates (BRIEF-84)

The charter (v1.2, D-017) planned 6 one-week sprints from 23 Nov 2026 to 3 Jan 2027, a buffer week to 10 Jan 2027, and
39 points in Sprint 1 of 143 in all. Real dates come from the git log (author date, local time).

| Epic | Planned sprint (dates) | Real dates | Difference |
|---|---|---|---|
| E0 Setup and governance | 1 (23 – 29 Nov) | 23 Nov | On plan |
| E1 Discovery and requirements | 1 (23 – 29 Nov) | 23 Nov | On plan |
| E2 Data contracts and synthetic data | 1 (23 – 29 Nov) | 23 Nov | On plan |
| E3 Source connectors | 2 (30 Nov – 6 Dec) | 23 Nov | 1 week early |
| E4 Compute and ranking | 2 (30 Nov – 6 Dec) | 23 Nov | 1 week early |
| E5 Brief writer | 3 (7 – 13 Dec) | 24 Nov (hosted check 24 Nov, 16:30) | 2 weeks early |
| E6 Checks and guardrails | 3 (7 – 13 Dec) | 24 Nov | 2 weeks early |
| E7 Evaluation: development set, sealed set written | 4 (14 – 20 Dec) | 24 Nov | 3 weeks early |
| E7 Evaluation: sealed run, report | 5 (21 – 27 Dec) | 24 Nov | 4 weeks early |
| E8 Web page | 5 (21 – 27 Dec) | 24 Nov | 4 weeks early |
| E9 Compliance | 5 (21 – 27 Dec) | 24 Nov | 4 weeks early |
| E10 Go-live: README, user guide | 6 (28 Dec – 3 Jan) | 24 Nov | 5 weeks early |
| E10 Go-live: checklist, public repo, sister links (BRIEF-79, BRIEF-81) | 6 (28 Dec – 3 Jan) | 1 Dec | 4 weeks early; checklist items 1 to 15 done, item 16 on Fri 4 Dec |
| Added: page layout, shared design system (BRIEF-88 to BRIEF-92) | Not planned | 25 Nov | Added scope (D-033 to D-037) |
| Added: live brief, four-app demo (BRIEF-93 to BRIEF-95) | Not planned | 29 Nov | Added scope (D-038, D-039) |
| Added: fixes found by the four-app demo (BRIEF-96, BRIEF-97) | Not planned | 30 Nov | Added scope; prompt `brief_v2` (D-040) |
| E10 Go-live: demo recordings (BRIEF-80, BRIEF-95) | 6 (28 Dec – 3 Jan) | 30 Nov (three briefs), 1 Dec (four apps) | 4 weeks early |
| Added: page and prompt changes after the recordings (BRIEF-99 to BRIEF-103) | Not planned | 1 Dec | Added scope; dark theme, short footer, 12-hour times, schedule links, no raw codes (D-043 to D-047); prompts `brief_v3`, `brief_v4` |
| E11 Resume bullets, case study | 6 (28 Dec – 3 Jan) | 24 Nov | 5 weeks early |
| E11 Retrospective, plan and real dates | 6 (28 Dec – 3 Jan) | Draft 25 Nov, final 1 Dec | 4 weeks early |

Points done by 25 Nov: 131 of 143. Open: BRIEF-79 (1), BRIEF-80 (2), BRIEF-81 (1), BRIEF-83 (2), BRIEF-84 (1), and
the optional BRIEF-64 (5). Tasks added with no points: BRIEF-87 (date pairs, 24 Nov), BRIEF-88 to BRIEF-92 (page
layout and design system, 25 Nov), BRIEF-93 to BRIEF-95 (live brief and four-app demo, 29 Nov), and BRIEF-96 and
BRIEF-97 (fixes from the demo, 30 Nov), and BRIEF-98 to BRIEF-103 (Citebook links and page and prompt changes,
30 Nov to 1 Dec). On 30 Nov the optional BRIEF-64 was dropped (D-041), so the plan has 138 points. Final count on
1 Dec: 137 of 138 points done. BRIEF-80 (2) was done on 30 Nov; BRIEF-81 (1), BRIEF-83 (2), and BRIEF-84 (1) on
1 Dec. BRIEF-79 (1) closes on Fri 4 Dec with go-live item 16 (weekly status and `RAID.md` with the go-live date).

Why the dates differ:

1. **The estimate used a one-week sprint for each group of epics.** The build work was done with an AI coding
   assistant in continuous sessions, with a stop at each acceptance check. Measured Sprint 1 velocity: 131 points
   against 39 planned. The points model did not predict this pace.
2. **The order changed once, by decision.** The sealed run waited for the web page (E8) and the live hosted check
   (D-028), so E8 came before the end of E7. This made the sealed run cover the page that ships.
3. **The one external dependency set the pace inside the day.** The hosted check (BRIEF-44), the comparison
   (BRIEF-60), and the sealed run (BRIEF-62) waited about 8 hours for the API key and the console spend limit (DP5).
4. **Human steps set the go-live date, not the build work.** The demo recordings and the approval to make the
   repository public were the critical path (the name in `CHARTER.md` was decided on 25 Nov, D-032); the plan gave
   them no special place. The four-app demo had a fixed date, because the Citebook calendar has open slots only to
   2026-12-05 (D-039); it was recorded on 1 Dec. The approval to make the repository public came the same day, and
   the repository went public a few hours after the last recording.
5. **R5 (holidays) and the buffer week (D-017) were not needed.** All work ended before the holidays.

Lesson for the next plan: estimate the work that a person must do (decisions, approvals, recordings, reviews) apart
from the build work, and plan the dates from those steps. Re-plan the later sprints at the Sprint 1 close (29 Nov),
as `JIRA_EPICS.md` asks.
