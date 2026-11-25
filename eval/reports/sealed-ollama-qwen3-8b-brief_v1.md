# Evaluation: sealed-ollama-qwen3-8b-brief_v1

- **Set:** `eval/sets/sealed` (20 days), SHA-256 `c270cce7e5f9204ef424f91900a75374bc78fe2e3b60d9f61e8102b786a2bc7e`
- **Passes:** 3
- **Model:** ollama `qwen3:8b`
- **Prompt version:** brief_v1
- **Run date:** 2026-11-24

## Charter targets

| Metric | Target | Result | Met |
|---|---|---|---|
| Planted urgent items shown in "Act today" | 100% | 100% (99/99) | yes |
| Planted safety items shown first | 100% | 100% (27/27) | yes |
| Numbers and dates that match the data, after checks | 100% | 100% (99/99) | yes |
| False alarms for each brief, on average | 1 or fewer | 0.00 (0 in 60 briefs) | yes |
| Quiet days shown as quiet | 90% or more | 100% (30/30) | yes |
| Prose words for each brief (2-minute read) | 300 or fewer in every brief | max 149; 0 over the limit | yes |
| Hosted-model cost for the run | less than $10.00 | $0.0000 | yes |

## Other measurements (no target)

- Highest false alarms in one brief: 0
- False alarms on quiet days: 0
- First-pass accuracy (model sentences that passed with no retry): 94% (93/99)
- Highest page word count: 272

## Misses

None.
