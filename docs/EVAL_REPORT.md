# Evaluation report

Status: **draft**. Development results only. The sealed run (BRIEF-62) and the hosted comparison (BRIEF-60) are not
done yet. The plan is in `docs/EVAL_PLAN.md`.

## 1. Development set results (2026-11-24, prompt `brief_v1`)

Full reports: `eval/reports/dev-ollama-qwen3-8b-brief_v1.md` and `eval/reports/dev-no-model.md`.

| Metric | Target | `qwen3:8b` | No model |
|---|---|---|---|
| Planted urgent items shown | 100% | 100% (21/21) | 100% (21/21) |
| Safety items shown first | 100% | 100% (6/6) | 100% (6/6) |
| Numbers and dates match, after checks | 100% | 100% (21/21) | 100% (21/21) |
| False alarms for each brief | 1 or fewer | 0.00 | 0.00 |
| Quiet days correct | 90% or more | 100% (10/10) | 100% (10/10) |
| Prose words, highest | 300 or fewer | 64 | 50 |
| Hosted cost | Less than $10 | $0 | $0 |

First-pass accuracy of `qwen3:8b`: 100% (21/21). The highest page word count is 158 (`qwen3:8b`) and 144 (no
model). The run of 30 days took about 20 seconds.

## 2. What the numbers do not say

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
