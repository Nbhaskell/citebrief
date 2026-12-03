# Compliance and security review

E9, 2026-11-24. Each item is closed or explained. Sources: charter Section 7, REQ-17 to REQ-21, TRD Section 9.

## 1. Data that goes to the hosted model (BRIEF-71)

The hosted model (Claude Haiku 5.5, D-024) is off by default. It runs only with `CITEBRIEF_MODEL_PROVIDER=hosted`,
`CITEBRIEF_ALLOW_HOSTED=true`, and an API key (REQ-17). Only synthetic data goes to it (charter Section 7). One
request holds exactly these parts (`citebrief/writer.py`):

| Part | Content | From |
|---|---|---|
| System message | The prompt file `prompts/brief_v4.md` (earlier versions stay in `prompts/`) | Repository |
| `NOW:` line | The as-of time, for example "Tue 24 Nov, 6:00 a.m." | Code |
| FACTS, for each "Act today" item | Item key, source, kind, group, the plain-words reason, late and expired flags, deadline, amount, received time | Code, computed from the record |
| FACTS, by kind | Inquiry: urgency, status. Booking: reference, status, start. Staff action: action type, status, booking reference. Invoice: entry type, status, due date, failed check codes | Source record fields (codes, dates, IDs) |
| DATA blocks | Inquiry text; staff action text; booking service and area; invoice vendor name and invoice number. Every `<` and `>` is removed first | Source text (untrusted) |
| Retry note (second attempt only) | Item keys, failure codes, and fixed hints | Code |
| Request settings | Model ID, `max_tokens`, effort `low`, the JSON schema of the reply | Code |

Not sent: the API key (an HTTP header only, never in a message), link bases, items that are not in "Act today", the
schedule, the "Since yesterday" counts, other days, and anything about the machine or the person running it.

## 2. The hosted provider's data-use terms (BRIEF-72)

Read on 2026-11-24. The Commercial Terms are the contract; the privacy pages are summaries.

| Question | Answer | Source |
|---|---|---|
| Training on API inputs and outputs | Not by default. The Commercial Terms say Anthropic "may not train models on Customer Content from Services". The privacy page names exceptions: feedback that the customer sends, or the customer's own choice to allow it | anthropic.com/legal/commercial-terms (effective 17 June 2025); privacy.claude.com article 7996868 (updated 18 August 2026) |
| Retention | Inputs and outputs are deleted within 30 days by default. Longer: up to 2 years when a usage-policy check flags a request, longer for services that the customer keeps data in, when the law requires it, and 5 years for feedback. A zero data retention agreement can shorten it | privacy.claude.com article 7996866 (updated 1 July 2026) |
| Ownership | The customer keeps all rights to its inputs and owns its outputs | Commercial Terms, section B |

Result: acceptable for this project. Only synthetic data is sent, and no feedback is sent. Not read: the Data
Processing Addendum and the Usage Policy, which add nothing for synthetic data. Which terms apply depends on the
account type that holds the API key; a Console API key falls under the Commercial Terms.

## 3. Logs (BRIEF-73)

`citebrief/log.py` writes `event=<name> key=value` lines. A string value must look like an ID or a code; any other
string is written as `REDACTED`, so source, prompt, and model text cannot reach a log line even by a coding error.
Events: `source`, `ranked`, `model_attempt`, `check_failure`, `template_text`, `brief_written`. `tests/test_log.py`
builds a day with planted text (an instruction, a phone number, an email address) in every inquiry and in the model
reply, and checks every log line (REQ-19).

## 4. Dependency audit (BRIEF-74)

| Audit | Result | Date |
|---|---|---|
| `pip-audit -r requirements.txt -r requirements-dev.txt` (pip-audit 2.10.1) | No known vulnerabilities found | 2026-11-24, 17:58 UTC |
| `npm audit` | Not applicable: the project has no Node dependencies (TRD Section 2) | 2026-11-24 |

`pip-audit` runs as a tool and is not a pinned dependency (D-030).

## 5. Pre-publish checklist (BRIEF-75)

The checklist was first run on 2026-11-24, while the repository was private, so that the remaining work before any public link was known. It was run again before the repository was made public on 2026-12-01 (`docs/GO_LIVE.md` item 10).

| Item | Status | Evidence | Fix |
|---|---|---|---|
| A stranger can run it from the README | **FAIL** | No `README.md` yet | E10 writes the README with the setup and run commands (BRIEF-77) |
| First impression (what it does, why trust it) | **FAIL** | Same: no README | E10 |
| Secrets in the working tree and the full history | PASS | `python -m tools.secret_scan --history` (gitleaks 8.30.1): no leaks; CI runs it on each push | None |
| `.env` ignored; `.env.example` placeholders only | PASS | `git check-ignore`: `.env`, `data/`, `out/`, `eval/runs/`, `.tools/`, `.claude/`, `CLAUDE.md`; `.env.example` has empty key and link bases | None |
| Personal data and local paths | PASS | `python -m tools.check_personal_info --all`: none in 215 files; no home-directory path in tracked files | None |
| Commit author email | PASS | All 31 commits use a GitHub no-reply address | None |
| Real names | Explained | The project lead's name is in `LICENSE` (copyright), as intended. `CHARTER.md` names roles only (D-032). All business data uses invented names from `fixtures/names.json` | Decide before a public link whether the charter keeps the name |
| License | PASS | `LICENSE` (MIT). Runtime dependencies are MIT, BSD, or Apache-2.0 (D-019, D-024, D-029) | The README must name the license (E10) |
| Third-party data | PASS | No third-party data. The snapshots come from the sister projects' own synthetic data (D-007) | None |
| Synthetic data is labelled | PASS | Every source file has `"synthetic": true`; each page shows "Demo data" and "Synthetic data. This page takes no action." | The README must say it too (E10) |
| Claims match evidence | PASS, for now | No public claim exists yet. `docs/EVAL_REPORT.md` labels every result as development, links its report files, and lists its limits | The README may quote sealed results only after BRIEF-62 |
| Tests and CI | PASS | A fresh clone passes 248 tests (1 skipped: it needs the Citedesk repository next to it); ruff passes; CI on `main` passes | None |
| Repository hygiene | PASS | 217 tracked files; the largest is 26 KB; no virtual environment, cache, or build output tracked | Add topics on GitHub when it goes public |
| Hardening for a hosted deployment | Not applicable | Nothing is hosted. The brief is static HTML with no server, form, or script (REQ-20). Model text is escaped (REQ-21). Logs hold IDs and codes only | None |
| Hosted spend limit | PASS | Monthly limit $5 and $5 prepaid credit, set in the provider console on 2026-11-24 before the first hosted call (D-031); not visible from the repository | None |
| Screenshots and recordings | PASS | Two demo recordings, checked frame by frame (`docs/GO_LIVE.md` item 8). Hosted as GitHub attachments and linked from the README since 2026-12-02; not tracked in git. Since 2026-12-03, three sample pages, their records, and one screenshot of each are tracked in `docs/samples/` (D-052): no path, key, email address, or real name; each file under 100 KB | None |

Most important fixes: write the README (E10); set and confirm the hosted spend limit before the first hosted call;
decide whether the charter keeps the project lead's name before any public link (done: removed, D-032).

Not checked: the hosted spend limit, the Data Processing Addendum, and the platforms other than Windows and Linux CI.

## 6. E9 acceptance

- This checklist is in `docs/COMPLIANCE.md`, with each item closed or explained: done.
- No API key or secret is in the git history: PASS (Section 5).
