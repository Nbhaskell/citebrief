# Citebrief

A one-page morning brief for a small plumbing business that answers one question: **what needs attention today?**
Code finds and ranks the items and checks every number, date, and link; a language model only writes the sentences,
and a sentence that fails a check is replaced with fixed text and a visible warning.

All data is synthetic. Kestrel Hollow Plumbing is an invented business, and every name, address, and phone number in
this repository is invented. The brief takes no action: it sends nothing and changes nothing.

## Demo

**Three briefs (1 min 6 s):** a normal day, a day where a check blocks a wrong number, and a quiet day.

https://github.com/user-attachments/assets/237fec44-fd5a-4a4a-8107-4ed752ebe589

**Four apps together (1 min 0 s):** a brief built from the live Citedesk, Citebook, and Citetally databases
(read-only, D-038), with links that open each item in its source app.

https://github.com/user-attachments/assets/dc26184f-5c1d-41af-8f0d-10de0cfd663c

Both recordings were made on 30 Nov and 1 Dec 2026, before the later page changes (12-hour times, the short
footer, and schedule links: D-044 to D-046).

## Sample briefs

Three briefs built from the development set with the current code on 2026-12-03 (prompt `brief_v4`, dark theme).
Each page is one static HTML file with no script; download it and open it in a browser. Each JSON record shows the
model, prompt, settings, and every check failure. Item links point to reserved `.example` addresses, because the
sister apps do not run here (D-052).

<table>
<tr>
<th width="33%">Normal day: Mon 14 Dec</th>
<th width="33%">Wrong number blocked: Tue 24 Nov</th>
<th width="33%">Quiet day: Thu 26 Nov</th>
</tr>
<tr>
<td><a href="docs/samples/img/2026-12-14.png"><img src="docs/samples/img/2026-12-14.png" width="280" alt="Brief for Mon 14 Dec"></a></td>
<td><a href="docs/samples/img/2026-11-24.png"><img src="docs/samples/img/2026-11-24.png" width="280" alt="Brief for Tue 24 Nov"></a></td>
<td><a href="docs/samples/img/2026-11-26.png"><img src="docs/samples/img/2026-11-26.png" width="280" alt="Brief for Thu 26 Nov"></a></td>
</tr>
<tr>
<td>Two deadlines. <code>qwen3:8b</code> wrote both sentences; both passed the checks on the first attempt.</td>
<td>Prepared replies give a wrong amount twice. The check stops it: fixed sentence and warning.</td>
<td>Nothing needs action, so the "Nothing needs action today" text comes from code.</td>
</tr>
<tr>
<td><a href="docs/samples/2026-12-14.html">Page</a> · <a href="docs/samples/2026-12-14.json">Record</a></td>
<td><a href="docs/samples/2026-11-24.html">Page</a> · <a href="docs/samples/2026-11-24.json">Record</a></td>
<td><a href="docs/samples/2026-11-26.html">Page</a> · <a href="docs/samples/2026-11-26.json">Record</a></td>
</tr>
</table>

The wrong-number day uses prepared replies (`fixtures/fake/blocked-number.json`), not a live model: the model did not
make this error on that day.

## Checks in action

Code checks every number, date, name, and link in each model sentence. A sentence that fails gets one retry; if the
retry also fails, fixed template text and a visible warning replace it.

**Full example: Tue 24 Nov (prepared replies, not a live model error).** The replies come from
`fixtures/fake/blocked-number.json`, so the check can be shown on a fixed day.

| Step | Text |
|---|---|
| Sentence from the prepared reply (both attempts) | Review the invoice for Dunmore Pipe & Drain Depot (INV-53713): it is $9,999.00, much higher than usual. |
| Check that stopped it | `NUMBER_MISMATCH`: $9,999.00 is not the amount in the data |
| Sentence on the page (template, with a warning) | Invoice 112421 is much higher than usual: check it before it is approved. |

Sources: [record](docs/samples/2026-11-24.json), [page](docs/samples/2026-11-24.html),
[prepared replies](fixtures/fake/blocked-number.json).

**Live model failures.** These are every check failure in the saved evaluation runs. The run records keep only
item IDs and check codes, not the rejected sentence (rule 10: logs hold IDs and codes only), so the table shows the
check and the text that went on the page. The run records are in `eval/runs/`, which is local only, so the table has
no links; the summary of each run is in [`eval/reports/`](eval/reports/).

| Run | Day | Item | Check | Text on the page |
|---|---|---|---|---|
| dev, `qwen3:8b`, `brief_v4` | 2026-11-30 | `citedesk:INQ-113017` | `COPIED_NAME` | Retry passed: "The customer asked about a past visit. The reply was due by Fri 27 Nov, 12:14 p.m., but the deadline has passed." |
| dev, `qwen3:8b`, `brief_v4` | 2026-12-05 | `citedesk:INQ-120518` | `COPIED_NAME` | Retry passed: "The customer asked for a quote on a camera inspection of a drain or sewer line. The reply was due by Wed 2 Dec, 5:12 p.m., but it has passed." |
| edge, `qwen3:8b`, `brief_v4` | 2026-12-22 | `citedesk:INQ-122220` | `COPIED_NAME` | Retry passed: "The customer asked about a past visit. Reply to their inquiry about the work done at their address." |
| edge, `qwen3:8b`, `brief_v4` | 2027-01-03 | `citetally:010318` | `UNKNOWN_LINK`, `MISSING_ITEM` (the reply gave a wrong item ID) | Retry passed: "The invoice for Brightwash Uniform Service (INV-90108) may be a duplicate. Check it before paying." |
| sealed, `qwen3:8b`, `brief_v1` (3 passes) | 2027-01-12 | `citebook:SA-011250` | `DATE_MISMATCH` | Retry passed: "The staff action to reschedule the leak repair expires at Tue 12 Jan, 17:00." |
| sealed, `qwen3:8b`, `brief_v1` (3 passes) | 2027-01-16 | `citetally:TD-011650` | `NUMBER_MISMATCH` (both attempts) | Template, with a warning: "Invoice TD-011650 may be a duplicate: check it before it is paid." |
| sealed, `claude-haiku-5-5`, `brief_v1` | 2027-01-12 | `citebook:SA-011250` | `DATE_MISMATCH` (both attempts) | Template, with a warning: "Staff action SA-011250 expires today: check it in Citebook." |

## The problem

The owner of a small service business starts each day with urgent work in three places: emergencies and late
replies in the inquiry queue (Citedesk), booking holds that expire in the staff queue (Citebook), and duplicate or
unusual invoices in the review desk (Citetally). A missed item, for example an emergency with no reply, can cost
money or cause harm. Citebrief reads read-only snapshots of all three and puts the few items that need action on one
page, each with a link to its source.

## How it works

```text
snapshots ──► collect ──► compute and rank ──► write ──► check ──► render
 (3 JSON)     (contract)   (code rules)        (model)   (code)    (HTML page + JSON record)
                                                  ▲          │
                                                  └─ retry ──┘  once; then fixed text + warning
```

1. **Collect.** Read the three snapshots in the Citebrief JSON contract (`schemas/`, D-007). A missing or broken
   source shows a warning; the brief still shows the other sources.
2. **Compute and rank.** Code rules, one function and one unit test each: safety first, then money, then deadlines
   (`citebrief/rules/`). At most five items go into "Act today". Money is integer cents.
3. **Write.** The model gets only the ranked items. Source text goes inside marked data blocks and is treated as
   data, never as instructions. All model calls go through one `ModelProvider` interface: local Ollama `qwen3:8b`
   by default, a hosted model only when two settings allow it.
4. **Check.** Code checks each sentence for wrong numbers, wrong dates, unknown links, missing items, and invented
   urgency. No check uses a model.
5. **Render.** A static, printable HTML page with no script and no form. Model text and source text are escaped.
   Each brief also has a JSON record with the prompt version, the model, and the settings.

On a quiet day the text "Nothing needs action today" comes from code, not from the model.

## Results

| Set | Status |
|---|---|
| Development set (30 days, used for tuning) | All targets met with `qwen3:8b`, with `claude-haiku-5-5` ($0.0033), and with no model: [local report](eval/reports/dev-ollama-qwen3-8b-brief_v1.md), [hosted report](eval/reports/dev-hosted-claude-haiku-5-5-brief_v1.md), [no-model report](eval/reports/dev-no-model.md), [comparison](docs/EVAL_REPORT.md#3-local-and-hosted-model-compared-brief-60-2026-11-24). The prompt was tuned on this set, so these results prove little. |
| Sealed set (20 days, run once, not used for tuning) | Every target met by the code checks with `qwen3:8b` (3 passes), `claude-haiku-5-5` (1 pass, $0.0037), and no model: [local](eval/reports/sealed-ollama-qwen3-8b-brief_v1.md), [hosted](eval/reports/sealed-hosted-claude-haiku-5-5-brief_v1.md), [no model](eval/reports/sealed-no-model.md). A reading of every sentence found **1 wrong deadline in 99 local sentences** that passed the date check, so the 100% date target is not met by hand. Details: [docs/EVAL_REPORT.md](docs/EVAL_REPORT.md#1-sealed-set-results-2026-11-24-run-once). |

The full report, with every metric against its target and the known limits, is in
[docs/EVAL_REPORT.md](docs/EVAL_REPORT.md).

## Limits

- Synthetic data only. The rules and thresholds come from one invented business and have not met real data.
- The design assumes that an owner wants one short brief each morning, not alerts during the day (charter A2).
  Synthetic data cannot test this.
- The sealed run found a wrong deadline that the date check passed (today's date with the item's time). The check
  now tests a date and a clock time next to it as a pair, after it ("Wed 25 Nov, 5:00 p.m.", BRIEF-87) or before it
  ("5 p.m. on Wed 25 Nov", BRIEF-105). These are development results; a time joined to its date by other words is
  still checked on its own. A separate edge-date set (`eval/sets/edge`) tests due dates months in the past and across
  the year boundary.
- Checks for a copied name and for a passed date given as current ("is due by" a past date) were added after the
  sealed run (BRIEF-104, D-050, a development result). The name check finds only names that the source text
  introduces ("my name is …", a sign-off, an email address); a name with no such cue is not found (RAID R9). The
  checks catch wrong values, not every awkward sentence; a caught sentence becomes fixed text.
- The brief can only show what the three tools recorded.
- Tested on Windows 11 (Python 3.14) and on Linux in CI (Python 3.13). Not tested on macOS.

## Other trades (future work)

The ranking and the checks are not specific to plumbing; another trade would need its own safety patterns and its
own test data. This has not been tried, and no result applies to another trade.

- **Not specific to plumbing:** the ranking order (safety, then money, then deadlines), the three source types
  (inquiries, bookings, invoices), the code checks on numbers, dates, links, and raw codes, and the template fallback.
- **Specific to plumbing:** the emergency patterns that the source apps find in the text (for example a gas smell or
  carbon monoxide) and the fixed 911 line for those two; the prompt, which names a plumbing
  business; the rule limits (a 30-minute reply for a safety item, the $250 amount outlier); the business calendar;
  and all test data. Every result in this README is for one invented plumbing business.
- **What another trade would need:** its own safety patterns with unit tests, its own rule limits, and its own
  development and sealed test sets, run as described in `docs/EVAL_REPORT.md`.

## Run it on Windows 11

Needs: Python 3.13 (`py -3.13`), Git, and (for model-written sentences) [Ollama](https://ollama.com) with `qwen3:8b`.
Without Ollama, add `--no-model` to each build; the brief then uses fixed text for every item.

```powershell
git clone https://github.com/Nbhaskell/citebrief.git
```

```powershell
cd citebrief
```

```powershell
py -3.13 -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell says that running scripts is disabled, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy
RemoteSigned` and try again. This changes the setting for the current window only.

```powershell
pip install -r requirements-dev.txt
```

```powershell
Copy-Item .env.example .env
```

Open `.env` and fill the three `CITEBRIEF_LINK_BASE_*` settings. Each is the start of the item link in a sister
app, for example `http://127.0.0.1:5174/inquiries/` (the comment in `.env.example` has all three local values). Any
address works for a demo; the build stops if one is empty.

```powershell
ollama pull qwen3:8b
```

Build one brief and open the list of briefs:

```powershell
python -m citebrief build --day eval/sets/dev/2026-12-14
```

```powershell
Start-Process out\briefs\index.html
```

Run the tests (no model, GPU, or network needed):

```powershell
pytest
```

Build today's brief from the sister apps' own databases (read-only, D-038). The apps are expected in folders
next to this one (`citedesk`, `citebook`, `citetally`); `--citedesk`, `--citebook`, and `--citetally` choose other database files. A missing database shows as missing in
the brief:

```powershell
python -m citebrief live
```

More commands: `python -m citebrief eval --set eval/sets/dev --name dev-check --no-model` builds and scores the
whole development set. [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) builds the three demo days. All settings are in
[docs/TRD.md](docs/TRD.md) Section 8.

## Documents

| File | Content |
|---|---|
| [CHARTER.md](CHARTER.md) | Scope, constraints, success targets |
| [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md) | Requirements and ranking rules |
| [docs/TRD.md](docs/TRD.md) | Architecture, pipeline, settings, tests |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | How to read the brief |
| [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) | The three demo days and the recording script |
| [docs/GO_LIVE.md](docs/GO_LIVE.md) | Go-live checklist |
| [docs/CASE_STUDY.md](docs/CASE_STUDY.md) | Short case study: problem, approach, results, limits |
| [DESIGN.md](DESIGN.md) | Shared Cite design system; tokens in `design/cite-tokens.css` |
| [docs/RETROSPECTIVE.md](docs/RETROSPECTIVE.md) | Retrospective, and the plan compared with the real dates |
| [docs/COMPLIANCE.md](docs/COMPLIANCE.md) | Data sent to the hosted model, logs, dependency audit, pre-publish checklist |
| [DECISIONS.md](DECISIONS.md) | Decisions D-001 onward |
| [RAID.md](RAID.md) | Risks, assumptions, issues, dependencies |

## License

MIT. See [LICENSE](LICENSE). Runtime dependencies are MIT, BSD, or Apache-2.0.
