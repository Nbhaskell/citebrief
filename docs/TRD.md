# Technical Requirements Document: Citebrief

Version 1.0. Companion to `CHARTER.md` and `docs/REQUIREMENTS.md`. The requirement IDs (REQ-nn) and rule IDs (S1, M1,
D1, O1) come from `docs/REQUIREMENTS.md`. Field names and values in the data contracts are defined in
`docs/BACKEND_SCHEMA.md` (written in E2) and must match exactly.

Demo data only. All business data in this project is invented.

## 1. Architecture overview

```mermaid
flowchart TD
    FX["Day folder<br/>source files in the Citebrief contract"] --> C1["1 Collect (code)<br/>validate, make BriefItems, source status"]
    BD["Business calendar<br/>fixtures/business/ (repository copy)"] --> C2
    C1 --> C2["2 Compute (code)<br/>deadlines, schedule, counts, totals, cents"]
    C2 --> C3["3 Rank (code)<br/>rules S, M, D, O"]
    C3 --> Q{"Any Act today item?"}
    Q -- no --> R["6 Render (code)<br/>HTML page + JSON record"]
    Q -- yes --> C4["4 Write (model)<br/>sentences for Act today items"]
    C4 --> C5["5 Check (code)<br/>numbers, dates, links, coverage, urgency"]
    C5 -- fail once --> C4
    C5 -- fail twice --> T["Template text for failed items<br/>+ warning banner"]
    C5 -- pass --> R
    T --> R
    MP["ModelProvider<br/>Ollama local (default)<br/>hosted (off by default)"] -.-> C4
```

Design rule: **the model writes the "Act today" sentences only. Code collects, computes, ranks, checks, and renders
everything else.** The model never decides what is urgent, what a number is, or what the owner must do. "Today's
schedule" and "Since yesterday" come from code only.

## 2. Technology choices

| Area | Choice | Why |
|---|---|---|
| Language | Python 3.13 | Charter Section 7; same as the sister projects |
| Data contracts | Pydantic v2 models; JSON Schema files exported from them | One source of truth; typed code and readable schemas |
| Time zones | `zoneinfo` with the `tzdata` package as a runtime dependency | Windows has no IANA time-zone database; Linux CI has one, so only Windows would fail without `tzdata` |
| HTML | Jinja2, `Environment(autoescape=True)` | Every value is escaped, whatever the template file extension (REQ-21) |
| HTTP to Ollama | Python standard library (`urllib.request`) | One local JSON call; no extra dependency |
| Model | Ollama, `qwen3:8b`, temperature 0, thinking off, behind `ModelProvider` | Local and free; same model as the sister projects |
| Hosted model | Claude Haiku 5.5 through the `anthropic` package (D-024), behind `ModelProvider` | Off by default; lowest current price |
| Tests | pytest | Unit tests need no model, GPU, or network |
| Lint | ruff | Same as the sister projects |
| Types | mypy, strict, with the pydantic plugin | Same as the sister projects; catches contract errors before tests run |
| Commit guards | `.githooks/pre-commit` (personal data, secrets) and `.githooks/commit-msg` (attribution, one voice) | A leak is stopped before it enters the history |
| Dependency audit | `pip-audit` | E9 |
| Secret scan | gitleaks, pinned version, on the full history | E9: no secret in the git history |
| CI | GitHub Actions on Linux: lint, types, tests, the personal-data check, and the secret scan | Charter Section 7 |

Licensing rule: no AGPL or other copyleft dependencies. Check the license of each new dependency before adding it.

No web framework, no front-end build, and no database. The brief is a static HTML file. This keeps the page read-only by
design (REQ-20): there is no server that can receive a request. Because there are no Node dependencies, the E9
`npm audit` step records "not applicable".

No LangChain or LlamaIndex. The pipeline is plain Python, so each step that shapes a number is visible.

## 3. Components

```
citebrief/
  citebrief/
    __main__.py          command line: build, eval
    config.py            settings from the environment, with defaults (Section 8)
    contracts/           Pydantic models for each source (the data contracts)
      citedesk.py
      citebook.py
      citetally.py
      business.py        office hours, closed dates, time zone
    connectors.py        read each source file into BriefItems; report source status
    items.py             BriefItem and SourceStatus models
    clock.py             as-of time, business days, close time, end of today
    compute.py           collect, rank, schedule rows, counts, totals (integer cents) for one day
    rules/               one function per rule, pure functions
      safety.py          S1, S2
      money.py           M1, M2, M3
      deadline.py        D1, D2, D3
      order.py           O1, O2, O3, O4
    template.py          every fixed text, and the no-model sentence for each item
    writer.py            prompt builder (data blocks) and model call
    checks/              the five checks, one pure function each (__init__.py)
      values.py          parse numbers, money, dates, and times into typed values
    providers/           ModelProvider, OllamaProvider, HostedProvider, FakeProvider
    record.py            the JSON record of each brief (REQ-18)
    render.py            HTML page
    pipeline.py          runs the stages in order; retry and fallback
    score.py             scoring against the answer keys (REQ-24)
    log.py               structured log helper (IDs and codes only)
  prompts/               brief_v1.md, brief_v2.md, ... (one file per prompt version)
  templates/             brief.html.j2, index.html.j2, brief.css (screen and print rules)
  schemas/               JSON Schema files exported from citebrief/contracts
  fixtures/
    business/            kestrel_hollow.json: office hours and closed dates, extracted from citedesk/universe/facts.json
    snapshots/           read-only snapshots of the sister databases, in the contract (Citetally: also its CSV export)
    fake/                FakeProvider responses, including the demo day with a wrong number
  eval/
    sets/dev/            development days and answer keys
    sets/edge/           edge-date days: far past and next-year due dates (BRIEF-105)
    reports/             evaluation results (tracked)
    runs/                briefs built by the evaluation (git-ignored)
  tools/
    snapshot_sources.py  read-only snapshot of each sister database (and the Citetally CSV) into fixtures/snapshots/
    extract_business.py  write fixtures/business/kestrel_hollow.json from citedesk/universe/facts.json
    generate_days.py     invented business days with planted problems and answer keys
    export_schemas.py    write schemas/ from the Pydantic models
    check_sets.py        set sizes and planted-type counts (REQ-23)
    hash_set.py          SHA-256 of a set: sorted paths, LF-normalized bytes
    check_personal_info.py  scan for real-looking names, addresses, and phone numbers
  tests/
    redteam.jsonl        sentences the checks must stop or allow (REQ-14)
  docs/
  out/                   generated briefs (git-ignored)
```

The sealed set is not in this repository until its run. Only its hash is committed before the run (Section 12).

## 4. Pipeline stages

The pipeline is one function call per day: `build(day_dir, as_of, provider) -> BriefRecord`. Each stage takes the output
of the stage before it. Only stage 4 calls a model.

### 4.1 Collect (code only)

- The business calendar (`fixtures/business/kestrel_hollow.json`) is configuration, not a source. It is a repository
  copy, so it is always present. A test compares it with `citedesk/universe/facts.json` when that file is available.
- Each source connector reads its file from the day folder and validates it against its contract.
- A missing file gives `SourceStatus(name, state="missing")`. A file that fails validation gives `state="broken"` and an
  error code. Neither stops the pipeline (REQ-05).
- Each record becomes one `BriefItem`. Connectors do not rank. They copy fields and flags only.

### 4.2 Compute (code only)

- All money is integer cents (REQ-12).
- `clock.py` turns the brief date into the as-of time: 06:00 America/Los_Angeles, stored as UTC (REQ-06).
- Business days are Monday to Saturday, except closed dates. Close time is 17:00 on weekdays and 12:00 on Saturday.
  On a Sunday or closed date, end of today is 23:59:59 (requirements Section 4).
- Item facts: deadline, `late`, `expired`, and the typed values (cents, counts, local date-times) that a sentence about
  the item may use.
- Schedule rows for "Today's schedule": start time, job, area, and status of each Citebook booking today, sorted by
  start time, a maximum of 10 rows, then the overflow count. A row carries the booking's conversation ID, if any,
  for its link (D-046). Also the count of open slots today, and the D3 notes for
  holds and actions that expire after today's close (REQ-10).
- "Since yesterday" values for the 24 hours before the as-of time: new inquiries, new bookings, cancellations, expired
  holds, invoices received, and their total in cents (REQ-11).
- The brief uses no averages or baselines (D-009).

### 4.3 Rank (code only)

- Each rule in `rules/` is a pure function: `(item, context) -> RuleResult | None`. The context holds the as-of time,
  the business calendar, and the config values (A6, A7).
- Order: O1 groups, O2 sort keys, O4 limit with the overflow line. O3: no matching across sources.
- The record sets `quiet=true` when there is no "Act today" item and no missing or broken source. The evaluation scores
  this field.

### 4.4 Write (model)

- Stage 4 runs only when "Act today" has one or more items. Otherwise `template.py` gives the REQ-16 text: "Nothing
  needs action today", or the missing-source text when a source is missing or broken.
- Input to the model: a `NOW:` line with the as-of time, then the ranked "Act today" items as JSON facts. Code
  formats every value a sentence may use, and gives a plain-words `reason` for each rule (D-025). Source text that
  must go to the model goes only inside data blocks (REQ-13):

  ```
  <<<DATA item="citedesk:1042">>>
  ...source text...
  <<<END DATA>>>
  ```

  Code removes every `<` and `>` character from source text before it builds a block, so source text cannot make or
  close a block.
- Output from the model: JSON, `{"items": [{"item": "<source>:<id>", "text": "<1-2 sentences>"}]}`. The provider sends
  the schema to Ollama in the `format` field and validates the reply with the Pydantic model.
- The prompt version is the file name in `prompts/`. The record stores the version, the model, and the settings
  (REQ-18).

### 4.5 Check (code only)

`checks/values.py` parses each sentence into typed values before any comparison:

1. Remove item keys (for example `citedesk:1042`).
2. Read dates and times first ("26 November", "Friday", "10:00", "10 a.m.", "today", "tomorrow") and turn each into a
   local date or date-time from the as-of time.
3. Read money ("$1,250", "$1,250.00", "1,250 dollars") into cents.
4. Read the remaining numbers into integers.

Each check is a pure function `(model_output, ranked_day) -> list[CheckFailure]`. A sentence is compared only with the
values of its own item.

| Check | Rule |
|---|---|
| `NUMBER_MISMATCH` | Each money value and number in a sentence is a value of that item. |
| `DATE_MISMATCH` | Each date and time in a sentence is a date or deadline of that item. |
| `UNKNOWN_LINK` | Each item key in the output is a ranked "Act today" item. |
| `MISSING_ITEM` | Each "Act today" item has a sentence. |
| `INVENTED_URGENCY` | An urgent word ("urgent", "emergency", "immediately", "asap"; whole words, any case) is only on a safety, late, or expired item. |
| `RAW_CODE` | A sentence has no word joined by underscores ("TOTAL_MATCH", "needs_review"), except an ID of its own item (D-047). |
| `COPIED_NAME` | A sentence has no email address and no word of a person's name that its own source text introduces ("my name is …", "this is …", "moved by …", a sign-off sentence that is only a name, or an email address) (D-050). |
| `PASSED_AS_CURRENT` | A present-tense deadline ("due by", "due on", "expires at", "ends at", "until", not after "was", "were", or "past") is not followed by a date before the brief date (D-050). |

- A reply that fails the schema (`INVALID_OUTPUT`) or a model error (`MODEL_ERROR`) fails every item.
- On any failure: one retry, with the item keys, failure codes, and a fix hint added to the prompt; never the failed
  sentence (REQ-15). A sentence that passes on either attempt is kept (D-026).
- On a second failure: each failed item gets its template sentence, and the record sets `warning=true`. The page shows
  the banner.
- Each value format above has cases in `tests/redteam.jsonl`.

### 4.6 Render (code only)

- Jinja2 (`autoescape=True`) writes `out/briefs/YYYY-MM-DD.html` and `out/briefs/YYYY-MM-DD.json` (the `BriefRecord`).
- Page layout, from top to bottom (requirements Section 3, REQ-08): header with the date, the as-of time, and the "Demo
  data" label; warnings; "Act today"; "Today's schedule"; "Since yesterday"; footer with one short line (model and
  prompt version), and the prompt version, the model, and the settings in a closed `<details>` element and in a
  print-only line (D-044).
- "Today's schedule" and "Since yesterday" are rendered from the compute values and `template.py` texts only.
- `out/briefs/index.html` lists the past briefs by date (REQ-27).
- Each item link is the base URL of its source plus the item ID (REQ-20). For Citebook it is the conversation ID,
  or nothing when the item has none, so the link opens the console queue (D-042).
- `brief.css` meets the E8 accessibility check: visible keyboard focus, text contrast of 4.5:1 or more, and no
  horizontal scroll at 360 px. Its `@media print` rules hide navigation and print link targets (REQ-22). The CSS
  is put inside each page, so one page is one file (D-029).
- The page has no form, no script, and no button.

### 4.7 Fixed texts

`template.py` holds each fixed text once. Each text has a test.

| Text | Source |
|---|---|
| "Gas or CO report: confirm that the customer was told to call 911." | S2 |
| "1 more item in the source tools" / "N more items in the source tools" | REQ-09 |
| "N more jobs in Citebook" | REQ-10 |
| "Closed today" | REQ-10 |
| "Possible instruction text in <item>; check it in the source tool before replying." | REQ-11 |
| "Nothing needs action today" | REQ-16 |
| "Nothing urgent in the sources that loaded. <Source> data is missing." (two sources: "Citebook and Citetally data is missing.") | REQ-16 |
| "Some sentences failed the checks and show fixed text. Check those items in the source tools." | REQ-15 |
| The no-model sentence for each item kind | REQ-15, E4 baseline |

## 5. Interfaces

```python
class ModelProvider(Protocol):
    name: str                         # "ollama", "hosted", or "fake"
    def generate_json(self, *, system: str, user: str, schema: type[BaseModel],
                      temperature: float = 0.0, max_tokens: int = 2000,
                      timeout_s: int = 120, seed: int | None = 0) -> "ModelResult": ...
    # ModelResult: parsed model, raw text, input_tokens, output_tokens, duration_ms, seed_used, cached
    # The hosted provider sends no temperature or seed (D-024).
    # A provider that does not support a seed ignores it and returns seed_used=None.

class BriefItem(BaseModel):
    source: Literal["citedesk", "citebook", "citetally"]
    source_id: str
    kind: str                         # for example "inquiry", "booking", "hold", "staff_action", "entry"
    received_at: datetime | None      # UTC
    amount_cents: int | None
    flags: list[str]                  # copied from the source: HEALTH_SAFETY, EMERGENCY, DUPLICATE_SUSPECT, ...
    source_record: SourceRecord       # the typed contract record (urgency, reply status, due date, expiry, ...)
    source_text: str | None           # untrusted; goes only into data blocks
    link: str                         # base URL + source_id
    # set by compute:
    deadline: datetime | None         # UTC
    late: bool = False
    expired: bool = False
    values: ItemValues                # cents, integers, local dates and date-times a sentence may use

class SourceStatus(BaseModel):
    name: str
    state: Literal["ok", "missing", "broken"]
    error_code: str | None = None
```

`SourceRecord` is the union of the contract models in `contracts/`. Its fields are defined in E2 (Q-01 to Q-04).
All model calls go through `ModelProvider`. Tests use `FakeProvider`, which returns fixed JSON from `fixtures/fake/`.

## 6. Local model and hosted model

- Default: `CITEBRIEF_MODEL_PROVIDER=ollama`. Nothing leaves the machine.
- `OllamaProvider` calls `/api/chat` with `"think": false`, `"format": <JSON schema>`, and `options.temperature` and
  `options.seed`. Thinking text cannot break the JSON or use the token limit.
- Hosted mode needs `CITEBRIEF_MODEL_PROVIDER=hosted` and `CITEBRIEF_ALLOW_HOSTED=true`. Without the second setting,
  the program stops at startup (REQ-17).
- The API key comes from `.env` as `CITEBRIEF_HOSTED_API_KEY`. It is never in the repository, a log, or a record.
- The hosted provider caches each response in `data/cache/`, keyed by the SHA-256 of the model, the settings, and the
  prompt (REQ-29). The cache is git-ignored.
- Spend limit: $10 in the provider console, set before the first hosted call (D-015). Each record stores the input and
  output tokens.
- Only synthetic data goes to a hosted model (charter Section 7).

## 7. Command line

| Command | Purpose |
|---|---|
| `python -m citebrief build --day eval/sets/dev/2026-12-01` | Build one brief into `out/briefs/` |
| `python -m citebrief build --day ... --no-model` | Build the template-only brief (E4 baseline) |
| `python -m citebrief live [--date YYYY-MM-DD] [--no-model] [--citedesk PATH] [--citebook PATH] [--citetally PATH]` | Take a read-only snapshot of the sister databases into `out/live/<date>/`, then build that day's brief (D-038) |
| `python -m citebrief eval --set eval/sets/dev --name dev-ollama --passes 1 [--no-model]` | Build and score every day of a set into `eval/runs/<name>/`, and write `eval/reports/<name>.md`; the provider comes from `CITEBRIEF_MODEL_PROVIDER` |
| `python tools/generate_days.py --set dev --seed 1` | Write the development days and answer keys |
| `python -m tools.generate_days --set edge --seed 115 --start 2026-12-20 --days 16 --quiet 3 --per-type 4 --edge-dates` | Write the edge-date days (BRIEF-105) |
| `python tools/snapshot_sources.py [--out FOLDER]` | Write read-only snapshots into `fixtures/snapshots/` (or `FOLDER`) |
| `python tools/extract_business.py` | Write `fixtures/business/kestrel_hollow.json` |
| `python tools/export_schemas.py` | Write `schemas/` from the contract models |
| `python -m tools.hash_set <folder>` | Print the SHA-256 of a set |

There is no HTTP server. The owner opens `out/briefs/index.html` in a browser.

## 8. Configuration

Settings come from the environment, with `.env` for local values. Empty values fall back to the defaults, except where
the table says "none".

| Setting | Default | Use |
|---|---|---|
| `CITEBRIEF_MODEL_PROVIDER` | `ollama` | `ollama`, `hosted`, or `fake` |
| `CITEBRIEF_FAKE_REPLIES` | empty | With `fake`: a JSON file of prepared replies, for example `fixtures/fake/blocked-number.json` (Section 15). Empty: no replies, so each sentence uses template text, with the warning |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama address |
| `CITEBRIEF_TEXT_MODEL` | `qwen3:8b` | Local model tag |
| `CITEBRIEF_ALLOW_HOSTED` | `false` | Hosted mode switch |
| `CITEBRIEF_HOSTED_API_KEY` | none | Hosted API key (E5) |
| `CITEBRIEF_HOSTED_MODEL` | `claude-haiku-5-5` | Hosted model (D-024) |
| `CITEBRIEF_REPLY_MINUTES_EMERGENCY` | `30` | A6, rule D1 |
| `CITEBRIEF_REPLY_BUSINESS_DAYS` | `1` | A6, rule D2 |
| `CITEBRIEF_OUTLIER_CENTS` | `25000` | A7, rule M2 |
| `CITEBRIEF_ACT_TODAY_MAX` | `5` | REQ-09 |
| `CITEBRIEF_LINK_BASE_CITEDESK` | none | REQ-20; the value is set in E3 |
| `CITEBRIEF_LINK_BASE_CITEBOOK` | none | REQ-20; the value is set in E3 |
| `CITEBRIEF_LINK_BASE_CITETALLY` | none | REQ-20; the value is set in E3 |

A build stops at startup if a link base is empty. Tests set their own values. The time zone (`America/Los_Angeles`)
and the as-of time (06:00) are constants, not settings (D-006). `.env.example` lists each setting when the code that
reads it exists.

## 9. Security and privacy

- Source text is untrusted. It goes to the model only inside data blocks, and never into the brief (REQ-11, REQ-13).
- Jinja2 autoescape is on for every template. A test plants HTML in a source and checks the page (REQ-21).
- Logs hold IDs, stage names, codes, and timings only. A test runs a day with planted text and checks every log line
  (REQ-19).
- No server, no form, and no outbound call except to Ollama on `127.0.0.1` or, when enabled, to the hosted provider.
- `tools/check_personal_info.py` runs in CI. It fails on phone numbers outside 555-01xx, email addresses outside
  `example.com`, and names that are not in the invented-name lists.
- The pre-commit hook runs the personal-data check and gitleaks on each commit. CI runs both on the full history. `pip-audit` runs in E9 as a tool, and its result is recorded with the date in `docs/COMPLIANCE.md`.

## 10. Observability

Each brief record holds: the brief date, the as-of time, the source states, `quiet`, the prompt version, the model, the
settings, the seed used, the check failures for each attempt, the retry count, the fallback items, the token counts,
and the duration of each stage. The evaluation reads these records.

## 11. Testing strategy

- One unit test for each rule in requirements Section 4, with the boundary cases written there.
- One test for each check, from `tests/redteam.jsonl`, including each value format in Section 4.5 (REQ-14).
- One test for each fixed text in Section 4.7.
- Contract tests: each snapshot and each generated day validates against its contract; `schemas/` matches the models;
  the Citetally snapshot totals match its CSV export (REQ-03); the business calendar matches its source.
- Schedule tests: 12 jobs give 10 rows and "2 more jobs in Citebook"; a closed day gives "Closed today" (REQ-10).
- Page tests: the layout order on a normal, a quiet, and a closed day (REQ-08); a link for each item; no form, script,
  or button (REQ-20); planted HTML shows as text (REQ-21); a contrast check of the colors in `brief.css` (E8).
- Pipeline tests with `FakeProvider`: normal day, quiet day, closed day, missing source, broken source, retry pass,
  retry fail.
- The clock is a parameter. No test reads the real clock.
- Model quality is measured by the evaluation (E7), not asserted in unit tests.

## 12. Evaluation design (summary)

- Sets: development 30 days (10 quiet), sealed 20 days (10 quiet); 2 or more closed days each; each planted type 3 or
  more times (REQ-23).
- Each day folder holds the source files and `answer_key.json`: the planted problems, the items that must be in "Act
  today", the safety items, and whether the day is quiet.
- A separate Claude session writes the sealed set without access to the code or prompts. The set stays outside this
  repository until its run. Its hash from `tools/hash_set.py` is committed before the run. The sealed set runs once,
  with the number of passes declared first (E7).
- `citebrief/score.py` reports each charter Section 5 metric against its target, and the extra measurements in REQ-24.
- The local and hosted comparison uses the same development set with `--provider ollama` and `--provider hosted`.
- Conventions: a held-out set, a declared number of passes, and known-bad checks (wrong sentences that the checks must
  stop).
- The CiteCheck adapter (E7, optional) is not designed. It was dropped on 2026-11-30 (D-041).

## 13. Performance

No charter target. E7 records the time per brief for each provider, from the stage durations in the records.

## 14. Error handling

| Case | Result |
|---|---|
| Source file missing or invalid | Brief builds; a warning line names the source (REQ-05) |
| Business calendar invalid | Build stops with an error code; it is a repository file, and a test guards it |
| Link base empty | Build stops at startup with an error code |
| Ollama not reachable | Brief builds with template text for all items and the warning banner |
| Model output not valid JSON | Counts as a failed check; retry, then template text |
| Hosted mode without the switch | Program stops at startup (REQ-17) |

## 15. Demo support

E10 needs one normal day, one day with a blocked wrong number, and one quiet day. The blocked-number day uses a
`FakeProvider` response in `fixtures/fake/` that has a wrong number on the first and second attempt. The page then
shows the template sentence and the warning banner.

## 16. Open technical questions

- Q-01 to Q-04 in `docs/REQUIREMENTS.md` (data contracts, E2).
- The page path and port of each sister web app, for the link bases (E3).
- The hosted model and its client library: closed by D-024.
