# Go-live checklist (BRIEF-79)

Go-live means: the repository is public, CI passes, and the README, the user guide, and the demo recording are in
place (charter D8, Sprint 6). Latest date: 10 January 2027. Each item needs evidence before it is ticked.

Status on 2026-11-25: in progress. Items that wait on other work name their blocker. A pre-check passed on
2026-11-25 for items 1, 10, and 11; these items run again on the go-live day.

## Before going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 1 | CI passes on `main` (ruff, format, mypy, pytest, personal-info check, secret scan) | Open | Pre-check 2026-11-25: CI passed on `main` at `cd8648b`. Locally: ruff, format, mypy, pytest 257 passed. Check the last run again on the go-live day |
| 2 | The README setup works in a fresh clone on Windows 11, exactly as written | Done 2026-11-24 | Fresh clone, Python 3.13 venv: `pip install`, `.env` from `.env.example`, one build, `pytest`: 253 passed, 1 skipped (needs the Citedesk repository next to it) |
| 3 | Hosted-model check done, with the spend limit set in the provider console | Done 2026-11-24 | BRIEF-44: one development day (2026-12-14), 0 check failures, about $0.0003; limit $5 (D-031). The API key expires on 2026-12-24 |
| 4 | Sealed set run once, and its results in `docs/EVAL_REPORT.md` | Done 2026-11-24 | BRIEF-62, frozen at `3e0e22a`; `docs/EVAL_REPORT.md` Section 1 |
| 5 | README "Results" shows the sealed results, with each number linked to its report | Done 2026-11-24 | README "Results", including the target missed by hand |
| 6 | User guide written | Done 2026-11-24 | `docs/USER_GUIDE.md` (BRIEF-78) |
| 7 | Demo recorded: one normal day, one blocked wrong number, one quiet day | Done 2026-11-30 | Recorded from `docs/DEMO_SCRIPT.md` (pages built with prompt `brief_v2`), 1 min 6 s, with narration. Stored outside the repository. Four-app recording (BRIEF-95, D-039) done 2026-12-01: 1 min 0 s, with narration, brief page in the dark theme (D-043), stored outside the repository |
| 8 | Recording checked frame by frame for paths, keys, email addresses, and real names | Done 2026-11-30 (three-brief recording), 2026-12-01 (four-app recording) | No path, key, email address, real name, notification, or other window found in either recording. The first four-app take showed the browser bookmarks bar and was recorded again |
| 9 | Decision on the project lead's name in `CHARTER.md` | Done 2026-11-25 | Removed; the charter names roles only (D-032). The name stays in `LICENSE` and in the git history |
| 10 | Pre-publish checklist run again, with no FAIL | Open | Pre-check 2026-11-25: the two README FAILs from E9 are fixed by `README.md`; 0 broken relative links in 31 tracked Markdown files. Full run on the go-live day, after item 9 |
| 11 | `python tools/secret_scan.py --history` and `python tools/check_personal_info.py --all` pass | Open | Pre-check 2026-11-25: no leaks in the history, no personal information in 307 files. Run again on the go-live day |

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
| 17 | Retrospective written | Open | Draft 2026-11-25: `docs/RETROSPECTIVE.md` (BRIEF-83, BRIEF-84); final after go-live |
