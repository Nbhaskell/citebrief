# Evaluation report

Status: **draft**. Development results only. The hosted comparison (BRIEF-60) is in Section 2. The sealed run
(BRIEF-62) is not done yet. The plan is in `docs/EVAL_PLAN.md`.

## 1. Development set results (2026-11-24, prompt `brief_v1`)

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

## 2. Local and hosted model compared (BRIEF-60, 2026-11-24)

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

## 3. What the numbers do not say

- **These are development results.** The development set comes from the same rules as the code, and prompt v1 was
  tuned on it (D-025). A score of 100% here shows that the code follows its own rules. It does not show that the
  rules or the sentences are right for the owner. The sealed set is the test.
- **The development days are easy.** No day has more than 2 items, so the limit of 5, the overflow line, and the
  order of several safety items are not tested by these runs. Unit tests cover them; the sealed set must too.
- **No metric scores the advice.** The checks prove that each number, date, and link is correct. A sentence can pass
  every check and still give weak advice or say "due by" a date that has passed (R9). Reading every brief in the
  review trial (E10) is the measure of this.
- **The model output is the same at each run.** With temperature 0 and seed 0, one pass on the development set gives
  no measure of variation; the sealed run uses 3 passes.
- **Time to read is an estimate** from a word count, not a measured time.
