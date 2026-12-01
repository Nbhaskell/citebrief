# Case study: Citebrief (BRIEF-86)

A short case study for interviews. All data is synthetic; Kestrel Hollow Plumbing is an invented business. Every
number below comes from `docs/EVAL_REPORT.md` v1.0.

## Problem

The owner of a small plumbing business starts each day with urgent work in three separate tools: emergencies and
late replies in the inquiry queue (Citedesk), booking holds that expire (Citebook), and duplicate or unusual
invoices (Citetally). A missed item can cost money or cause harm, for example a gas report with no call back. The
question for the project: can one short page each morning show every item that needs action today, in the right
order, with values that can be trusted?

## Approach

- **Code decides, the model writes.** Seven rules in code find and rank the items: safety first, then money, then
  deadlines, at most five non-safety items. The language model gets only the ranked items and writes one sentence
  for each. Money is integer cents.
- **Code checks every sentence.** Five checks test each number, date, link, missing item, and urgent word against the
  computed data. A failed sentence gets one retry, then fixed template text and a visible warning. No check uses a
  model.
- **Local first.** The default model is `qwen3:8b` on the local machine. A hosted model runs only when two settings
  allow it, behind a $5 spend limit in the provider console.
- **Untrusted source text.** Customer text goes inside marked data blocks, and the page renders all text as text,
  never as HTML. The page has no script, no form, and no button that acts.
- **Honest evaluation.** 30 development days for tuning. A separate session wrote 20 sealed days from the data
  contract only; the set was hashed, kept outside the repository, and run once at a frozen commit.

## Results (sealed set, run once)

| Charter target | Result |
|---|---|
| Planted urgent items shown: 100% | 33 of 33 in every run, also with no model |
| Safety items first: 100% | 9 of 9 |
| False alarms: 1 or fewer for each brief | 0 |
| Quiet days correct: 90% or more | 10 of 10 |
| Prose words: 300 or fewer | Highest 251 |
| Numbers and dates match: 100% | Code checks: 100%. By hand: 98 of 99 local sentences (**not met**) |
| Hosted cost: less than $10 | $0.0073 for all hosted calls in the project |

The ranking does not need the model: the no-model brief found every planted item. The local model stayed the
default; the hosted model wrote clearer sentences about deadlines but added advice that the data did not give.

## What went wrong, and what was done

A reading of every sealed sentence found one wrong deadline that the checks passed: the model joined today's date to
the item's real time ("Reply by Fri 8 Jan, 09:00"; the deadline was Thu 7 Jan). The date check tested dates and
times one by one. The report states the miss, and the README states it. The check now tests a date and its time as a
pair (BRIEF-87): on all 201 recorded sentences it stops that one sentence and no other. This is labeled a
development result; the sealed numbers did not change.

## Limits

- Synthetic data only; the rules have not met real data.
- One trade only. The ranking and the checks are not specific to plumbing, but the safety patterns, the rule limits,
  and all test data are; another trade would need its own (README, "Other trades").
- No metric scores the advice in a sentence. Passed dates given as current and advice not in the data were found
  only by reading.
- The assumption that an owner wants one morning brief, not alerts during the day, is not tested (charter A2).

## How the project was run

- **Jira project BRIEF:** 12 epics (E0 to E11), each task with acceptance criteria, moved To Do, In Progress, Done,
  with a comment that gives the evidence and the commit.
- **RAID log (`RAID.md`):** risks, assumptions, issues, and dependencies, each with evidence. Example: R3 (wrong
  number or date) stays open after the sealed run, with the finding recorded.
- **Weekly status reports (`status/`):** progress against the plan, evaluation results, RAID changes, and help
  needed.
- **Decision log (`DECISIONS.md`):** each decision that the charter does not cover, for example the $5 spend limit
  (D-031).
