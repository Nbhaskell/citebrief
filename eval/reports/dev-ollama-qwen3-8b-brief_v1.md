# Evaluation: dev-ollama-qwen3-8b-brief_v1

- **Set:** `eval/sets/dev` (30 days), SHA-256 `5d27d8ce450f8739a08c93fb0776fcd30a6c4d982f799076050fb1efab867966`
- **Passes:** 1
- **Model:** ollama `qwen3:8b`
- **Prompt version:** brief_v1
- **Run date:** 2026-11-24

## Charter targets

| Metric | Target | Result | Met |
|---|---|---|---|
| Planted urgent items shown in "Act today" | 100% | 100% (21/21) | yes |
| Planted safety items shown first | 100% | 100% (6/6) | yes |
| Numbers and dates that match the data, after checks | 100% | 100% (21/21) | yes |
| False alarms for each brief, on average | 1 or fewer | 0.00 (0 in 30 briefs) | yes |
| Quiet days shown as quiet | 90% or more | 100% (10/10) | yes |
| Prose words for each brief (2-minute read) | 300 or fewer in every brief | max 64; 0 over the limit | yes |
| Hosted-model cost for the run | less than $10.00 | $0.0000 | yes |

## Other measurements (no target)

- Highest false alarms in one brief: 0
- False alarms on quiet days: 0
- First-pass accuracy (model sentences that passed with no retry): 100% (21/21)
- Highest page word count (estimate until E8): 90

## Misses

None.
