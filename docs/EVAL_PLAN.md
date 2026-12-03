# Evaluation plan

Version 1.0, 2026-11-24 (BRIEF-57). Sources: charter Section 5, REQ-23 to REQ-25, D-014, TRD Section 12.

## 1. Question

Does the brief show the owner every item that needs action today, in the right order, with correct values, few
false alarms, and a short text? The answer comes from a set of days that was not used for tuning.

## 2. Sets

| Set | Days | Quiet | Closed | Made by | Used for |
|---|---|---|---|---|---|
| Development (`eval/sets/dev`) | 30 | 10 | 2 or more | `tools/generate_days.py`, seed 1 | Tuning, as often as needed |
| Edge dates (`eval/sets/edge`) | 16 | 3 | 5 | `tools/generate_days.py --edge-dates`, seed 115, 20 Dec 2026 to 4 Jan 2027, 4 of each type | Tuning the date checks: overdue invoices due 2 to 120 days back, across the year boundary, and invoices due 20 to 60 days ahead (BRIEF-105, D-051) |
| Sealed | 20 | 10 | 2 or more | A separate Claude session (Section 5) | One run only (Section 6) |

Each planted problem type appears 3 or more times in each set. `tools/check_sets.py` checks the counts.

## 3. Metrics and targets

`citebrief/score.py` scores each brief from its saved record and a fresh no-model computation of the same day. It
reads item keys, codes, and counts only.

| Metric | Definition | Target |
|---|---|---|
| Planted urgent items shown | Answer-key "Act today" keys that are in the brief's "Act today", over all of them | 100% |
| Safety items shown first | Answer-key safety keys that are in the brief's leading safety block, over all of them | 100% |
| Numbers and dates match, after checks | Final sentences that pass the E6 checks, over all sentences | 100% |
| False alarms | Brief "Act today" keys that are not answer-key keys, on average for each brief | 1 or fewer |
| Quiet days correct | Quiet answer-key days whose brief has no item and shows "Nothing needs action today" | 90% or more |
| Time to read | Words in "Act today" and "Since yesterday" (sentences, S2 lines, overflow line, empty text, since lines) | 300 or fewer in every brief |
| Hosted cost | Uncached hosted tokens at the D-024 price | Less than $10 |

Measurements with no target (REQ-24): the highest false-alarm count in one brief, false alarms on quiet days,
first-pass accuracy for each model, and the highest page word count: every visible word of the rendered page, footer
included.

## 4. Runs

`python -m citebrief eval --set <set> --name <name> [--passes N] [--no-model]` builds every day into
`eval/runs/<name>/pass-N/` (git-ignored), scores it, and writes `eval/reports/<name>.md` (tracked). The provider
comes from `CITEBRIEF_MODEL_PROVIDER`.

| Run | Set | Model | Passes |
|---|---|---|---|
| Baseline | Development, then sealed | None (template text) | 1 |
| Local | Development, then sealed | `qwen3:8b` (the default) | 3 on the sealed set; 1 on the development set |
| Hosted | Development, then sealed | `claude-haiku-5-5` | 1 (cost); after BRIEF-44 is Done |

The local model runs at temperature 0 with seed 0. Three sealed passes show whether its output is stable. The charter
targets are judged on the local runs; every pass is reported, not the best one.

## 5. The sealed set

- A separate Claude session writes it from `docs/SEALED_SET_BRIEF.md` and copies of the contract files only. It
  does not see the code, the prompts, the generator, or the development set.
- It works in a folder outside this repository. The set stays outside the repository until its run.
- `tools/check_sets.py` checks the counts (counts only, no content), and `python -m tools.hash_set <folder>` gives
  its SHA-256. The hash is committed in this file before the run.

Sealed set hash (2026-11-24, `python -m tools.hash_set`, 20 days from 2027-01-04 to 2027-01-23):
`c270cce7e5f9204ef424f91900a75374bc78fe2e3b60d9f61e8102b786a2bc7e`. Before the hash, `tools/check_sets.py` found item
keys with no source record and business names outside the allowed lists. Both were fixed in the set's own folder,
with `business_names.json` added to its inputs, and the check then passed. Neither the check nor the fix exposed the set's
content to this repository.

## 6. Rules for the sealed run

1. The code, the prompt, and the settings are frozen at a commit, and the report names that commit.
2. The runs and passes in Section 4 are declared here before the run and are not changed after it.
3. Each run happens once. The report shows every metric against its target, including the targets that are missed.
4. Any change after the run is a development result and is labeled so.

## 7. Known limits

- The development set comes from the same rules as the code, so its results show that the code follows the rules,
  not that the rules are correct.
- No metric scores the quality of the advice in a sentence (R9). The review trial (E10) reads every brief.
- The time to read is estimated from a word count, not measured with a reader.
