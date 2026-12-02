# Go-live checklist (BRIEF-79)

Go-live means: the repository is public, CI passes, and the README, the user guide, and the demo recording are in
place (charter D8, Sprint 6). Latest date: 10 January 2027. Each item needs evidence before it is ticked.

Go-live day: 2026-12-01. The repository was made public on that day (BRIEF-81), and items 1 to 17 are done.

## Before going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 1 | CI passes on `main` (ruff, format, mypy, pytest, personal-info check, secret scan) | Done 2026-12-01 | CI passed on `main` at `8d2a053`, the commit that was made public |
| 2 | The README setup works in a fresh clone on Windows 11, exactly as written | Done 2026-11-24 | Fresh clone, Python 3.13 venv: `pip install`, `.env` from `.env.example`, one build, `pytest`: 253 passed, 1 skipped (needs the Citedesk repository next to it) |
| 3 | Hosted-model check done, with the spend limit set in the provider console | Done 2026-11-24 | BRIEF-44: one development day (2026-12-14), 0 check failures, about $0.0003; limit $5 (D-031). The API key expires on 2026-12-24 |
| 4 | Sealed set run once, and its results in `docs/EVAL_REPORT.md` | Done 2026-11-24 | BRIEF-62, frozen at `3e0e22a`; `docs/EVAL_REPORT.md` Section 1 |
| 5 | README "Results" shows the sealed results, with each number linked to its report | Done 2026-11-24 | README "Results", including the target missed by hand |
| 6 | User guide written | Done 2026-11-24 | `docs/USER_GUIDE.md` (BRIEF-78) |
| 7 | Demo recorded: one normal day, one blocked wrong number, one quiet day | Done 2026-11-30 | Recorded from `docs/DEMO_SCRIPT.md` (pages built with prompt `brief_v2`), 1 min 6 s, with narration. Stored outside the repository. Four-app recording (BRIEF-95, D-039) done 2026-12-01: 1 min 0 s, with narration, brief page in the dark theme (D-043), stored outside the repository. On 2026-12-02 copies under 10 MB (30 frames per second, narration kept) were uploaded as GitHub attachments and linked from the README "Demo" section |
| 8 | Recording checked frame by frame for paths, keys, email addresses, and real names | Done 2026-11-30 (three-brief recording), 2026-12-01 (four-app recording) | No path, key, email address, real name, notification, or other window found in either recording. The first four-app take showed the browser bookmarks bar and was recorded again |
| 9 | Decision on the project lead's name in `CHARTER.md` | Done 2026-11-25 | Removed; the charter names roles only (D-032). The name stays in `LICENSE` and in the git history |
| 10 | Pre-publish checklist run again, with no FAIL | Done 2026-12-01 | No FAIL: no `.env`, data, database, or recording tracked; no file over 1 MB; 0 broken relative links in 38 tracked Markdown files; no personal-note wording outside the checker's own tests; `CLAUDE.md` is git-ignored; all 82 commits use the GitHub no-reply email; `pip-audit` 2.10.1: no known vulnerabilities |
| 11 | `python tools/secret_scan.py --history` and `python tools/check_personal_info.py --all` pass | Done 2026-12-01 | No leaks in the history; no personal information in 316 files |

## Going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 12 | Repository visibility set to public on GitHub | Done 2026-12-01 | BRIEF-81; private vulnerability reporting turned on (`SECURITY.md`) |
| 13 | Description and topics set on GitHub | Done 2026-12-01 | Topics: evaluation, human-in-the-loop, llm, ollama, python, small-business, synthetic-data |
| 14 | The sister projects (Citedesk, Citebook, Citetally) link to Citebrief | Done 2026-12-01 | One README line in each (D-048), merged by pull request: citedesk #48, citebook #3, citetally #59 |
| 15 | A fresh clone from GitHub builds one brief | Done 2026-12-01 | Clone with no credentials, Python 3.13 venv, `pip install`, `.env` from `.env.example` with the three link bases filled as the README says: one brief built with `qwen3:8b` and `brief_v4`, no warning; `pytest`: 274 passed, 1 skipped |

## After going public

| # | Item | Status | Evidence or blocker |
|---|---|---|---|
| 16 | Weekly status and `RAID.md` updated with the go-live date | Done 2026-12-01 | `status/2026-12-01.md`, the final report; `RAID.md` review at project close (D-049) |
| 17 | Retrospective written | Done 2026-12-01 | `docs/RETROSPECTIVE.md`, final version (BRIEF-83, BRIEF-84) |
