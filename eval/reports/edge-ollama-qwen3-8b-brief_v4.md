# Evaluation: edge-ollama-qwen3-8b-brief_v4

- **Set:** `eval/sets/edge` (16 days), SHA-256 `755905fe93b41e0b2c6f15f8c4432e11bfeb29c47fc12d1ab35edcf19e19f21c`
- **Passes:** 1
- **Model:** ollama `qwen3:8b`
- **Prompt version:** brief_v4
- **Run date:** 2026-12-03

## Charter targets

| Metric | Target | Result | Met |
|---|---|---|---|
| Planted urgent items shown in "Act today" | 100% | 100% (28/28) | yes |
| Planted safety items shown first | 100% | 100% (8/8) | yes |
| Numbers and dates that match the data, after checks | 100% | 100% (28/28) | yes |
| False alarms for each brief, on average | 1 or fewer | 0.00 (0 in 16 briefs) | yes |
| Quiet days shown as quiet | 90% or more | 100% (3/3) | yes |
| Prose words for each brief (2-minute read) | 300 or fewer in every brief | max 96; 0 over the limit | yes |
| Hosted-model cost for the run | less than $10.00 | $0.0000 | yes |

## Other measurements (no target)

- Highest false alarms in one brief: 0
- False alarms on quiet days: 0
- First-pass accuracy (model sentences that passed with no retry): 93% (26/28)
- Highest page word count: 226

## Misses

None.
