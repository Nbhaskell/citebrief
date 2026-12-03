# Evaluation report

Version 1.0, 2026-11-24 (BRIEF-63). Final for prompt `brief_v1`. The plan is in `docs/EVAL_PLAN.md`; the charter
targets are in charter Section 5.

## Summary

The question (`docs/EVAL_PLAN.md` Section 1): does the brief show every item that needs action today, in the right
order, with correct values, few false alarms, and a short text, on days that were not used for tuning?

- **Yes for the ranking.** On the sealed set, code found every planted urgent item (33 of 33), put every safety item
  first, raised no false alarm, and showed every quiet day as quiet. This holds with no model at all, so the ranking
  does not depend on the model (A4).
- **Not fully for the values.** The code checks passed every sentence, but a reading found 1 wrong deadline in 99
  local sentences. The 100% target is not met by hand. The check was fixed after the run (BRIEF-87); that fix is a
  development result.
- **Yes for length and cost.** The longest prose was 251 words (limit 300). All hosted calls in the project cost
  $0.0073 (target less than $10; console limit $5).
- **The advice is not measured.** Passed dates given as current (R9), one false "it has been resolved", and hosted
  advice not in the data were found only by reading (Section 1). Since 2026-12-03 a code check stops a passed date
  given as current and a copied name (BRIEF-104, a development result, later in Section 1); the sealed numbers do not change.

The local model `qwen3:8b` stays the default: it meets the same code-checked targets at no cost and keeps the data on the machine.

## 1. Sealed set results (2026-11-24, run once)

- **Frozen at:** commit `3e0e22a`, prompt `brief_v1`, settings from `.env.example` with demo link bases.
- **Set:** `eval/sets/sealed` (20 days, 2027-01-04 to 2027-01-23), SHA-256
  `c270cce7e5f9204ef424f91900a75374bc78fe2e3b60d9f61e8102b786a2bc7e`, the same hash as recorded before the run. The
  set was copied into the repository at the run (`docs/EVAL_PLAN.md` Section 5).
- **Runs as declared:** `qwen3:8b` 3 passes, `claude-haiku-5-5` 1 pass, no model 1 pass. Full reports:
  `eval/reports/sealed-ollama-qwen3-8b-brief_v1.md`, `eval/reports/sealed-hosted-claude-haiku-5-5-brief_v1.md`,
  `eval/reports/sealed-no-model.md`.

| Metric | Target | `qwen3:8b` (3 passes) | `claude-haiku-5-5` | No model |
|---|---|---|---|---|
| Planted urgent items shown | 100% | 100% (99/99) | 100% (33/33) | 100% (33/33) |
| Safety items shown first | 100% | 100% (27/27) | 100% (9/9) | 100% (9/9) |
| Numbers and dates match, after checks (code checks) | 100% | 100% (99/99) | 100% (33/33) | 100% (33/33) |
| Numbers and dates match, after checks (read by hand) | 100% | **Not met:** 98/99 (1 wrong in pass 1) | 100% (33/33) | 100% (33/33) |
| False alarms for each brief | 1 or fewer | 0.00 | 0.00 | 0.00 |
| Quiet days correct | 90% or more | 100% (30/30) | 100% (10/10) | 100% (10/10) |
| Prose words, highest | 300 or fewer | 149 | 251 | 109 |
| Hosted cost | Less than $10 (as declared; console limit $5, D-031) | $0 | $0.0037 | $0 |

Hosted cost for the full evaluation (charter Section 5): $0.0003 (BRIEF-44 check) + $0.0033 (development pass) +
$0.0037 (sealed pass) = **$0.0073**, against the declared $10 target and the $5 console limit. The cost is computed from the token counts at the D-024
price, not read from the provider invoice.

Other measurements (no target):

- Highest false alarms in one brief: 0 in every run. False alarms on quiet days: 0 in every run.

- First-pass accuracy: `qwen3:8b` 94% (93/99), `claude-haiku-5-5` 97% (32/33).
- Template fallback with a warning: `qwen3:8b` 1 item in each pass (2027-01-16, NUMBER_MISMATCH); `claude-haiku-5-5`
  1 item (2027-01-12, DATE_MISMATCH on both attempts).
- Highest page word count: 272 (`qwen3:8b`), 377 (`claude-haiku-5-5`), 234 (no model). The charter target counts the
  prose sections only.
- One day (2027-01-08) has 2 safety items and 7 others: "Act today" shows the 2 safety items, then 5 others, and the
  overflow line gives 2 more (charter: safety items do not count toward the maximum of 5).
- Local stability: passes 2 and 3 are the same; pass 1 differs in 19 of 33 sentences, although temperature is 0 and
  seed is 0.

Found by reading every sealed sentence (no metric covers these):

- **A wrong deadline passed the checks.** On 2027-01-08 (DQ-010851), pass 1 of `qwen3:8b` wrote "Reply by Fri 8 Jan,
  09:00". The deadline was Thu 7 Jan, 09:00, and it had passed. The date check tests a date and a time one by one, so
  today's date joined to the deadline's time passed. The code names this limit (`citebrief/checks/__init__.py`); the
  sealed set is the first case that hits it. Risk R3 is not closed.
- **Passed dates as current (R9).** `qwen3:8b` wrote "due by Tue 5 Jan" on 2027-01-08 in all 3 passes; hosted 0.
- **Statements not in the data.** `qwen3:8b` pass 1 told the reader to reply "that it has been resolved"
  (2027-01-04) for an inquiry with no reply. `claude-haiku-5-5` again adds advice, for example "send someone to the
  home now".
- Neither model gives the 911 text on gas or CO reports; only the template does.

These results are final for `brief_v1`. Any fix after this run is a development result (`docs/EVAL_PLAN.md`
Section 6).

**Development result after the sealed run (BRIEF-87, 2026-11-24).** The date check now also tests a date and the
clock time right after it as one pair ("Fri 8 Jan, 09:00", "today at 08:19"). The new check was run on all 201
recorded model sentences (development and sealed, local and hosted): it stops the wrong deadline above and gives
no new failure on the other 200. A time written before its date ("09:00 on Fri 8 Jan") was still checked one by one; since 2026-12-03 it is paired too
(BRIEF-105, below).
The sealed numbers above do not change.

**Development results after the sealed run (BRIEF-96 and BRIEF-97, 2026-11-30).** BRIEF-96: the date check now uses
the weekday to pick the year of a date that has no year, so "Wed 11 Mar" seen from 30 Nov 2026 reads as a past date.
BRIEF-97 (D-040, prompt `brief_v2`): an overdue invoice has the "late" fact and an overdue reason. The development
set run again with `qwen3:8b` meets every target, with the same results as `brief_v1`
(`eval/reports/dev-ollama-qwen3-8b-brief_v2.md`). The sealed numbers above do not change.

**Development results with 12-hour times (BRIEF-101, D-045, prompt `brief_v3`, 2026-12-01).** The facts, the `NOW:`
line, and the page give times as "8:19 a.m." in place of "08:19". The development set run again with `qwen3:8b` meets
every target, with 100% first-pass accuracy (21/21), the same as `brief_v2`
(`eval/reports/dev-ollama-qwen3-8b-brief_v3.md`). Every time in the model sentences has "a.m." or "p.m.". A reading
of the sentences found one that names a customer ("A customer named …"), against the prompt rule; `brief_v2` did not
write that name on the same day. The names are synthetic, but no code check stops a name, and no metric counts it.

**Development results with no raw codes (BRIEF-103, D-047, prompt `brief_v4`, 2026-12-01).** In the four-app demo
brief built with `brief_v3`, three invoice sentences named Citetally check codes ("resolve the UNKNOWN_VENDOR and
TOTAL_MATCH issues"). The facts gave the raw codes, and no check stopped them. The facts now give each check and
status in plain words, and the `RAW_CODE` check stops a word joined by underscores. The development set run again with
`qwen3:8b` meets every target, with 100% first-pass accuracy (21/21) and no code in any sentence
(`eval/reports/dev-ollama-qwen3-8b-brief_v4.md`). The demo brief has no code and no warning. The sentence that names a
customer is still in this run.

**Development results with the name and passed-date checks (BRIEF-104, D-050, prompt `brief_v4`, 2026-12-03).** Two
checks were added: `COPIED_NAME` and `PASSED_AS_CURRENT`. On the 233 saved model sentences of every earlier run
(development and sealed), they stop 3 sentences with a customer name (`brief_v3` 1, `brief_v4` 2) and 5 with a passed
date given as current (development `brief_v1` 2; sealed local 3, one item in all 3 passes), and no correct sentence.
The development set run again with `qwen3:8b` meets every target. First-pass accuracy is 90% (19/21): the two
sentences with a name failed the first attempt and passed on the retry, with "the customer" in place of the name, so
no template text was used (`eval/reports/dev-ollama-qwen3-8b-brief_v4-brief104.md`). This run had no passed date given
as current. The sealed numbers above do not change.

**Edge-date set (BRIEF-105, D-051, prompt `brief_v4`, 2026-12-03).** A new tuning set, `eval/sets/edge`, has 16 days
from 20 Dec 2026 to 4 Jan 2027: overdue invoices due 2 to 120 days back (two of them on January days with due dates in
2026, 60 and 92 days back) and invoices due 20 to 60 days ahead. The date check now also pairs a time written before
its date. With no model and with `qwen3:8b`, every target is met: 28 of 28 urgent items, 8 of 8 safety items first,
28 of 28 sentences with correct numbers and dates, 0 false alarms, 3 of 3 quiet days. `qwen3:8b` first-pass accuracy
is 93% (26/28): one sentence copied a customer name and one reply had a broken item key; both passed on the retry, and
no template text was used (`eval/reports/edge-no-model.md`, `eval/reports/edge-ollama-qwen3-8b-brief_v4.md`). The
model wrote each overdue invoice as "past due", and the 92-day case as "was due by Tue 3 Nov". 16 days is a small set,
and its seed was chosen to put overdue invoices in January.

## 2. Development set results (2026-11-24, prompt `brief_v1`)

Full reports: `eval/reports/dev-ollama-qwen3-8b-brief_v1.md`, `eval/reports/dev-hosted-claude-haiku-5-5-brief_v1.md`,
and `eval/reports/dev-no-model.md`.

| Metric | Target | `qwen3:8b` | `claude-haiku-5-5` | No model |
|---|---|---|---|---|
| Planted urgent items shown | 100% | 100% (21/21) | 100% (21/21) | 100% (21/21) |
| Safety items shown first | 100% | 100% (6/6) | 100% (6/6) | 100% (6/6) |
| Numbers and dates match, after checks | 100% | 100% (21/21) | 100% (21/21) | 100% (21/21) |
| False alarms for each brief | 1 or fewer | 0.00 | 0.00 | 0.00 |
| Quiet days correct | 90% or more | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| Prose words, highest | 300 or fewer | 64 | 92 | 50 |
| Hosted cost | Less than $10 | $0 | $0.0033 | $0 |

First-pass accuracy: 100% (21/21) for both models. The highest page word count is 158 (`qwen3:8b`), 185
(`claude-haiku-5-5`), and 144 (no model). The local run of 30 days took about 20 seconds.

## 3. Local and hosted model compared (BRIEF-60, 2026-11-24)

Same set, same prompt (`brief_v1`), same checks, one pass each. The hosted run made 18 calls (the 19th day came from
the cache of the BRIEF-44 check): 24,124 input and 2,267 output tokens in all, $0.0033 for the run.

| Measure | `qwen3:8b` (local) | `claude-haiku-5-5` (hosted) |
|---|---|---|
| Charter targets met | 7 of 7 | 7 of 7 |
| Words for each item, mean (highest) | 20.1 (29) | 34.5 (44) |
| Time for each call, median (highest) | 0.7 s (1.3 s) | 1.4 s (3.3 s) |
| Passed deadline given as if still to come (R9) | 2 of 21 | 0 of 21 |
| Advice not in the data, for example "send someone to the house" | 0 of 21 | 3 of 21 |
| Cost for 30 days | $0 | $0.0033 |

From a reading of all 21 sentence pairs:

- The hosted sentences are more complete. Each gives the amount or the deadline and says plainly when a deadline has
  passed. The local model gave a passed due date as current two times (2026-12-11 and 2026-12-16, rule M3), and one
  time named the wrong action for a held booking ("complete the service" instead of confirm or release, 2026-12-07).
- The hosted sentences are about 70% longer, and three of them add advice that the data does not give (2026-12-04,
  2026-12-17, and 2026-12-23: send someone, the first job, call immediately). No check catches this, because the checks
  test values, not advice.
- Neither model tells the reader to confirm that the customer was told to call 911 on a gas or CO report. That text
  is in the template only.

Result: the local model stays the default (charter Section 7). It meets every target at no cost and keeps all data on
the machine. The hosted model writes clearer sentences on deadlines, which is evidence for R9; its extra advice is a
new point for the review trial. The hosted model runs one pass on the sealed set, as declared in `docs/EVAL_PLAN.md`.

## 4. What the numbers do not say

- **The code checks score their own blind spot as a pass.** The "numbers and dates match" metric uses the same
  checks as the pipeline, so the wrong deadline in Section 1 scored as correct. Only reading found it.
- **The sealed set is synthetic too.** A separate session wrote it from the contract, so it tests the rules on new
  days, not on real data. It does not show that the rules or the sentences are right for the owner.
- **The development days are easy.** No day has more than 2 items. The sealed set has one day with 9 items, so the
  limit of 5 and the overflow line were tested once.
- **No metric scores the advice.** The checks prove that each number, date, and link is correct. A sentence can pass
  every check and still give weak advice or say "due by" a date that has passed (R9). Reading every brief in the
  review trial (E10) is the measure of this.
- **Three passes are a small sample.** The local output changed between pass 1 and pass 2 with the same seed, so
  one pass does not show what the model writes on a given day.
- **Time to read is an estimate** from a word count, not a measured time.
- **The reading is one review.** The sentence-by-sentence findings come from one reading of each sentence, with no
  second reviewer. A count such as "advice not in the data" depends on judgment.
- **The 911 text comes from the template only.** No model sentence on a gas or CO report tells the reader to confirm
  the 911 instruction. The page shows the item first, but the sentence does not carry that step.
