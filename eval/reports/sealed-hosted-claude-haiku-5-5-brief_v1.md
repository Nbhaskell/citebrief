# Evaluation: sealed-hosted-claude-haiku-5-5-brief_v1

- **Set:** `eval/sets/sealed` (20 days), SHA-256 `c270cce7e5f9204ef424f91900a75374bc78fe2e3b60d9f61e8102b786a2bc7e`
- **Passes:** 1
- **Model:** hosted `claude-haiku-5-5`
- **Prompt version:** brief_v1
- **Run date:** 2026-11-24

## Charter targets

| Metric | Target | Result | Met |
|---|---|---|---|
| Planted urgent items shown in "Act today" | 100% | 100% (33/33) | yes |
| Planted safety items shown first | 100% | 100% (9/9) | yes |
| Numbers and dates that match the data, after checks | 100% | 100% (33/33) | yes |
| False alarms for each brief, on average | 1 or fewer | 0.00 (0 in 20 briefs) | yes |
| Quiet days shown as quiet | 90% or more | 100% (10/10) | yes |
| Prose words for each brief (2-minute read) | 300 or fewer in every brief | max 251; 0 over the limit | yes |
| Hosted-model cost for the run | less than $10.00 | $0.0037 | yes |

## Other measurements (no target)

- Highest false alarms in one brief: 0
- False alarms on quiet days: 0
- First-pass accuracy (model sentences that passed with no retry): 97% (32/33)
- Highest page word count: 377

## Misses

None.
