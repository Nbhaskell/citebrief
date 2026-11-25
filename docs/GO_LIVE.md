# Go-live checklist (BRIEF-79)

Go-live means: the repository is public, CI passes, and the README, the user guide, and the demo recording are in
place (charter D8, Sprint 6). Latest date: 10 January 2027. Each item needs evidence before it is ticked.

Status on 2026-11-24: draft. Items that wait on other work name their blocker.

## Before going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 1 | CI passes on `main` (ruff, format, mypy, pytest, personal-info check, secret scan) | Open | Check the last run on `main` on the go-live day |
| 2 | The README setup works in a fresh clone on Windows 11, exactly as written | Done 2026-11-24 | Fresh clone, Python 3.13 venv: `pip install`, `.env` from `.env.example`, one build, `pytest`: 253 passed, 1 skipped (needs the Citedesk repository next to it) |
| 3 | Hosted-model check done, with the spend limit set in the provider console | Done 2026-11-24 | BRIEF-44: one development day (2026-12-14), 0 check failures, about $0.0003; limit $5 (D-031). The API key expires on 2026-12-24 |
| 4 | Sealed set run once, and its results in `docs/EVAL_REPORT.md` | Done 2026-11-24 | BRIEF-62, frozen at `3e0e22a`; `docs/EVAL_REPORT.md` Section 1 |
| 5 | README "Results" shows the sealed results, with each number linked to its report | Done 2026-11-24 | README "Results", including the target missed by hand |
| 6 | User guide written | Done 2026-11-24 | `docs/USER_GUIDE.md` (BRIEF-78) |
| 7 | Demo recorded: one normal day, one blocked wrong number, one quiet day | Open | Script and demo days ready: `docs/DEMO_SCRIPT.md`, `tests/test_demo.py`. Recording not made |
| 8 | Recording checked frame by frame for paths, keys, email addresses, and real names | Open | After item 7 |
| 9 | Decision on the project lead's name in `CHARTER.md` | Open | COMPLIANCE.md Section 5 "Real names" |
| 10 | Pre-publish checklist run again, with no FAIL | Open | Run on the go-live day; the two README FAILs from E9 are fixed by `README.md` |
| 11 | `python tools/secret_scan.py --history` and `python tools/check_personal_info.py --all` pass | Open | Run on the go-live day |

## Going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 12 | Repository visibility set to public on GitHub | Open | BRIEF-81, after items 1 to 11 |
| 13 | Description and topics set on GitHub | Open | BRIEF-81 |
| 14 | The sister projects (Citedesk, Citebook, Citetally) link to Citebrief | Open | BRIEF-81 |
| 15 | A fresh clone from GitHub builds one brief | Open | After item 12 |

## After going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 16 | Weekly status and `RAID.md` updated with the go-live date | Open | Friday after go-live |
| 17 | Retrospective written | Open | E11 |
