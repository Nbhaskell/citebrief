# Decisions

Decisions the charter and the Jira epic list do not cover. Each entry says what was chosen and why. Newest last.

## Sprint 1

### D-001. `CLAUDE.md` is local and untracked
E0 asks for a repo `CLAUDE.md`. The other Cite projects keep `CLAUDE.md` and `CLAUDE.local.md` in `.gitignore`, so
this project does the same. The design rules that must be public also live in the charter (Section 7) and in this log.

### D-002. RAID "Owner" column renamed to "Lead"
In this project, "owner" means the simulated business owner. The RAID log uses "Lead" for the project role that is
responsible for an item, so the two meanings stay apart.

### D-003. Line endings: LF
`.gitattributes` sets `* text=auto eol=lf`, so Windows checkouts and the Linux CI runner agree.

### D-004. E0 tooling: pytest and ruff only
CI runs `ruff check`, `ruff format --check`, and `pytest` on Python 3.13. Type checking, the personal-data check
script, and the secret scan are added when there is code for them to check (E2 adds the personal-data check script).

### D-005. Three design rules added from the other Cite projects
The charter does not state these rules, but they follow from it and the other Cite projects use them:
- **Model output and source text are shown as text, never as HTML.** This supports the prompt-injection response to R6.
- **Logs hold IDs and codes only, not source text.** E9 tests this.
- **No AGPL or other copyleft dependencies.** Check the license before adding a library.

## Charter review (2026-11-23)

A structured review of charter v1.0 produced D-006 to D-016. Charter v1.1 holds the results (Section 3.1 for the
brief rules).

### D-006. Fixed as-of clock: 06:00 America/Los_Angeles
The brief uses a fixed as-of time from the day's data, not the real clock, so each test gives the same result. The
zone is Citebook's `business_tz`; all three sources store UTC. "Since yesterday" is the previous 24 hours. The brief is
built every day; on a closed day the schedule section says "Closed today" from code.

### D-007. Business rules from `citedesk/universe/`; Citebrief owns its data contract
rag-project holds a different business, not Kestrel Hollow. The Kestrel Hollow documents are in
`citedesk/universe/` (Citebook has an identical copy), so DP4 now points there and rag-project leaves the scope.
Citedesk and Citebook have no data export, only SQLite and an API. Citebrief therefore defines its own JSON contract;
a read-only script snapshots each sister database into `fixtures/`, and the day generator writes the same contract.
The sister repos do not change. A1 now reads "fits on the date of the fixture snapshot".

### D-008. Safety rule: union of source flags
The sources disagree on what an emergency is: Citedesk includes electrical, Citebook includes uncontrolled leaks,
Citetally has no safety concept. An item is a safety item if any source flags it (Citedesk `HEALTH_SAFETY` or urgency
`urgent`, Citebook `EMERGENCY`). This favors no missed item over fewer false alarms; R7 tracks the cost. A gas or CO
report is a safety item even though the business does no gas work, with a fixed line asking to confirm the 911
instruction.

### D-009. Money rule; Citetally `AMOUNT_OUTLIER` is the only outlier rule
"Act today" money items: an unapproved `DUPLICATE_SUSPECT`, an `AMOUNT_OUTLIER` of $250 or more (A7), or an invoice
due today or tomorrow. Citetally `due_date` is often missing; an invoice with no due date gets no deadline rank. The E4
story "compute baselines and flag unusual values" is removed, so two outlier rules cannot disagree.

### D-010. Deadline rules and reply times
The business documents state no reply time. A6 sets 30 minutes for an emergency inquiry and 1 business day for other
inquiries, as config values. A Citebook hold (`hold_expires_at`) or staff-queue action (`expires_at`) that expires
before the end of today's office hours goes to "Act today"; later expiries are schedule notes.

### D-011. Order, limits, and no cross-source matching
Order: safety, money, deadlines; inside a group, earliest deadline, larger amount, then oldest `received_at`. "Act
today" shows a maximum of 5 items; safety items do not count toward the maximum, and code writes the overflow line.
Items from different sources are not matched, because the sources share no ID and a match by name or text is a guess
that can hide an item.

### D-012. Brief content from code
"Since yesterday" holds only code-computed counts and totals, plus a fixed line for each `INJECTION_SUSPECTED` or
`SUSPICIOUS_TEXT` item. Source text is never quoted. Links come from a base URL per source in config; the link check
confirms that the ID exists in the loaded data. A missing source is named; if the loaded sources show nothing urgent,
fixed text says so and the day does not count as quiet.

### D-013. Failed check: template text replaces the failed sentence
Charter v1.0 showed the brief with a warning after one failed retry, which would show a sentence known to be wrong.
v1.1 replaces each failed sentence with the fixed template text for that item (the no-model brief from E4) and shows a
warning banner. R3's response changes to match.

### D-014. Evaluation sets and measurements
Development set: 30 days (10 quiet). Sealed set: 20 days (10 quiet). Each set has 2 or more closed days, and each
planted problem type appears 3 or more times. Ten quiet days make the 90% target meaningful (one miss is 10 points).
The 300-word limit applies to the prose sections only; the schedule table has a maximum of 10 rows, and the total page
word count is also reported. The false-alarm target stays "average 1 or fewer"; the report also shows the highest
count in one brief and the count on quiet days. Because D-013 makes "numbers match" 100% by design, the report also
shows first-pass accuracy for each model.

### D-015. Spend limit $10; hosted model chosen in E5
The hosted-model spend limit is $10 for the whole project, set in the provider console before the first hosted call.
This closes I1. The hosted model is chosen in E5 from current prices and recorded here. A need for more spend in E7
needs a new decision first.

### D-016. Charter v1.1 approved
The name Citebrief is kept. A2 is accepted as not testable with synthetic data; the README states this limit. Charter
v1.1, with D-006 to D-015, is approved on 2026-11-23, before Sprint 1 starts on 2026-11-30.

### D-017. Sprint 1 starts on 2026-11-23; one buffer week before go-live
E0 was complete and charter v1.1 was approved on 2026-11-23, so nothing blocked Sprint 1. Sprint 1 starts on
2026-11-23 instead of 2026-11-30, and all sprints move 1 week earlier (Sprint 6 ends on 2027-01-03). The go-live date
stays at 2027-01-10, so 4 - 10 January becomes a buffer week. The holidays now fall in Sprints 5 and 6, and the buffer
week improves the response to R5. Charter v1.2 records the new dates. E0 work done before the sprint start counts in
Sprint 1.

### D-018. Requirements v0.2 approved
`docs/CLIENT_BRIEF.md` and `docs/REQUIREMENTS.md` v0.2 are approved on 2026-11-23. This closes E1 (D1 in the charter).
The approval includes the 8 details in Section 7 of the requirements, which charter v1.2 does not cover: Saturday as
a business day with a 12:00 close; the 30-minute and close-time boundaries; expired open holds and overdue invoices in
"Act today"; gas and CO patterns as safety triggers; the singular overflow line; the schedule overflow line; the full
sort order inside a group; and the hosted provider and a basic print style as must-have. Open questions Q-01 to Q-04
go to the E2 data contracts.

### D-019. Exact dependency pins and the license check
`requirements.txt` holds the runtime packages (`pydantic`, `tzdata`, and their dependencies) and
`requirements-dev.txt` holds the tools (`pytest`, `ruff`, `mypy`, and their dependencies), all at exact versions.
A fresh virtual environment installed from the two files on 2026-11-23, and ruff, mypy, and pytest passed in it.
License check of the 19 installed packages: MIT (13), BSD (2), Apache-2.0 (1), Apache-2.0 or BSD-2-Clause (1),
PSF-2.0 (1), and MPL-2.0 (1: `pathspec`, through `mypy`). `pathspec` is accepted as a narrow exception to the
no-copyleft rule: it is weak, file-level copyleft, development-only, unmodified, and not shipped. AGPL and GPL stay
banned, and any new copyleft or runtime MPL dependency needs a new decision.

### D-020. Commit guards and full CI from Sprint 1
This replaces the "added later" part of D-004. Before E2 adds synthetic people and sister-data snapshots, the
project has:
- `.githooks/pre-commit`: `tools/check_personal_info.py --staged` and `tools/secret_scan.py --staged` (pinned
  gitleaks in `.tools/`).
- `.githooks/commit-msg`: no assistant attribution line and no first-person wording in a commit message.
- CI: ruff, mypy (strict, pydantic plugin), pytest, the personal-data check on all tracked files, and gitleaks on the
  full history.

The personal-data checker comes from the shared project setup with two changes. "The owner" is allowed, because in
this project "owner" is the simulated business owner (D-002); the wording rule flags the words for the people who build
the project instead. First person inside quotes is allowed, for the owner's question "What needs my attention today?".
The hooks run a Python candidate before they use it, because the Windows Store `python3` stub passes `command -v`
but does not run. Each hook was proven on 2026-11-23: a personal email, a token-shaped string, an attribution line,
and a first-person message were each refused, and no commit was made.

### D-021. Answers to the E2 open questions (Q-01 to Q-04)
The sister schemas and code were read on 2026-11-23. `docs/BACKEND_SCHEMA.md` holds the details.
- **Q-01.** Citedesk sends nothing. An inquiry counts as replied when its status is `approved` or `exported`, and as
  closed when it is `resolved` or `archived`. All other statuses are open, and rules D1 and D2 apply to them.
- **Q-02.** A Citetally entry is handled when its document status is `approved`, `exported`, `rejected`, or
  `duplicate`. This follows Citetally's own split between settled and not-live documents.
- **Q-03.** `AMOUNT_OUTLIER` compares the entry total (`total_minor`). A check counts as failed when `passed = 0` and it
  is not overridden. Citetally stores all 14 checks for every document, so a stored check alone means nothing.
- **Q-04.** Both projects use the pattern names `gas_smell` and `carbon_monoxide`. Citebook stores them; Citedesk keeps
  only a yes/no flag, so the snapshot tool runs the Citedesk patterns on the text and keeps the names only.

One finding changes how rule D3 works in practice: Citebook sets an expiry only on held bookings and on `proposed`
actions. Staff-queue (`pending_staff`) actions and emergency handoffs never expire, so D3 finds them through the held
booking. The rule text does not change.

### D-022. Rule S1: replied reports stay; closed records do not count
- A safety report that already has a reply (Citedesk `approved` or `exported`) is still a safety item. A reply does
  not end the danger, and rule S2 asks to confirm the 911 instruction.
- S1 applies only to records that are not closed: Citedesk inquiries that are not `resolved` or `archived`, and
  Citebook actions that are open (`proposed`, `customer_confirmed`, `pending_staff`). A closed record was handled by
  staff, or is spam or a duplicate, and showing it again adds false alarms (R2).

### D-023. Rule M2 skips handled invoices
`AMOUNT_OUTLIER` does not block approval in Citetally, so an approved invoice keeps its failed check. Without a
filter, the same approved invoice would be in "Act today" every day. Rule M2 now skips handled entries, as M1 and M3
do. This changes requirements v0.2 rule M2; the other rules do not change.

### D-024. Hosted model: Claude Haiku 5.5, through the Anthropic Python SDK
- Model `claude-haiku-5-5`, the lowest-price current Claude model: $0.10 per 1M input tokens and $0.50 per 1M output
  tokens for prompts up to 100K tokens (Anthropic price list, checked on 2026-11-24). One brief uses about 800 input
  and 130 output tokens, so the $10 limit (D-015) covers many full evaluation runs.
- Client: the official `anthropic` package 2.13.0 (Apache-2.0). Its dependencies are permissive: anyio, h11,
  docstring_parser, jiter, sniffio, truststore (MIT); httpx2, httpcore2, idna (BSD-3-Clause); opentelemetry-api
  (Apache-2.0). No copyleft license. All are exact pins in `requirements.txt`.
- The request uses structured output (a JSON schema) and effort `low`. The API (version 2026-10-21) rejects
  `temperature` and has no seed, so the hosted provider sends neither and records `seed_used` as none.
- Replies that pass the schema are cached in `data/cache/` (git-ignored), keyed by the SHA-256 of the request
  (REQ-29). Hosted mode stops at startup without `CITEBRIEF_ALLOW_HOSTED=true` and an API key (REQ-17).

### D-025. The model gets the time of the brief and a reason for each item
A trial of prompt v1 on development days gave sentences that missed the point of an item (a hold that expires
today was described by its job time) and that gave a passed time as a deadline. The user message now starts with
`NOW:` (the as-of time), and each item's facts carry a plain-words `reason` for its rule in place of the rule ID.
Both come from code. Tuning used the development set only.

### D-026. Check details that TRD Section 4.5 does not cover
- The values an item allows: its money amount, its IDs (item ID, booking reference, invoice number), the dates and
  times of its record and deadline, the numbers in its own source text (for example "2 outlets"), and the brief date
  ("today"). An item ID that is a plain number (Citetally) is an allowed number.
- A date without a year is read as the nearest date with that month and day. A bare weekday must be a full name, and
  the month May must start with a capital, because "sat", "wed", and "may" are also words.
- A date and a time are checked one by one, not as a pair. This can allow a real date joined to another real time of
  the same item; E7 measures whether this happens.
- A sentence that passes on either attempt is kept; only an item that fails both attempts gets template text. A model
  error counts as a failed attempt for every item.
- The template sentence names the item ID and no other value, so it always passes the checks. A test proves this on
  every development day.
- A trial on the 30 development days with `qwen3:8b`: 21 sentences, all passed on the first attempt. The checks prove
  that values are correct, not that the advice is useful; E7 measures usefulness.

### D-027. Evaluation details (docs/EVAL_PLAN.md)
- Scoring reads the saved record and a fresh no-model computation of the same day, with the record's own rule
  settings. It is in `citebrief/score.py`, with the code it scores, so that mypy and the tests cover it.
- The answer key lists "Act today" after the limit of 5. An item left out by the limit is not a miss.
- Passes are declared before the sealed run: the local model 3 passes, the hosted model 1 pass, the no-model
  baseline 1 pass. The targets are judged on the local runs, and every pass is reported.
- The sealed-set author gets copies of the schemas, the business calendar, the invented names, and two documents
  (requirements and backend schema) in a folder outside this repository, and never opens the repository.
- The page word count is every visible word of the rendered page (from E8 on; an estimate before it).

### D-028. The sealed run waits for E8 and the hosted check
The sealed set is run once (BRIEF-62), after E8 renders the page and after the live hosted check (BRIEF-44). The run
then covers the page that ships, uses the real page word count, and includes the declared hosted pass. Until then,
the code may change freely; at the run, the code is frozen at a named commit (docs/EVAL_PLAN.md Section 6).

### D-029. Page details that the TRD does not cover
- Jinja2 3.1.6 and MarkupSafe 3.0.4 (both BSD-3-Clause, no copyleft) are exact pins in `requirements.txt`.
- The CSS (screen and print rules in one file) is put inside each page, so each brief is one file that opens and
  prints on its own. The CSS is the one value marked safe; every other value is escaped (REQ-21).
- No previous and next links: a page built today cannot know later dates. "All briefs" gives the choice of date.
- When a source is missing, "Since yesterday" shows one line that says so in place of its counts, so a missing
  source never shows as 0.
- The accessibility check (BRIEF-69) on 2026-11-24: an automated contrast test of each color pair (all 4.5:1 or
  more), a 360 px check in a browser (no horizontal page scroll), and a keyboard check (Tab reaches each link, with a
  3 px focus outline). The one-page print check (REQ-26) is from the page height: a normal development day is about
  half an A4 page on screen.

### D-030. Compliance details (docs/COMPLIANCE.md)
- `pip-audit` 2.10.1 (Apache-2.0) runs as a tool, not as a pinned dependency. One of its own dependencies, `certifi`,
  is MPL-2.0 (file-level copyleft), as `pathspec` is (D-019); a tool that is not shipped does not change the
  project's license. The audit result is recorded with its date.
- The log helper writes any string that is not an ID or a code as `REDACTED`, rather than raising an error, so a log
  line can never stop a brief and can never hold source text.
- The hosted data-use terms are acceptable for synthetic data: no training by default, 30-day retention by default,
  and the customer owns the outputs (read on 2026-11-24).

### D-031. Hosted spend limit set to $5, lower than D-015
The provider console has a monthly spend limit of $5 and $5 of prepaid credit (set on 2026-11-24, before the first
hosted call). This is stricter than the $10 in D-015, so D-015 still holds as the upper bound. The first hosted call
(BRIEF-44, one development day) used 1,506 input and 202 output tokens, about $0.0003, so the planned hosted runs
(BRIEF-60, BRIEF-62) fit well inside $5. A need for more than $5 needs a new decision first.

### D-032. The charter names roles, not the project lead
`CHARTER.md` now says "Project lead" where it gave the project lead's name (header, Section 6, Section 13). Decided on
2026-11-25, before the repository goes public (GO_LIVE item 9). The name stays in `LICENSE`, because an MIT copyright
line needs a holder. Earlier versions of the charter and the commit author fields in the git history still hold the
name; this change does not rewrite history.

### D-033. The brief page uses a status-page dashboard layout
On 2026-11-25 the brief page and the list of briefs changed from a plain document to a status-page dashboard
(design brief v1.1): a top bar, four summary tiles, white cards on a light grey page, a Sources card, and status
pills. The aim is a clearer and more professional page for the demo. All values on the page still come from code; the
tiles show "Missing", never 0, for a missing source. The rules stay: no script, no form, autoescape on, contrast of
4.5:1 or more for each tested color pair, no horizontal scroll at 360 px, one-column print. No chart is added,
because the brief has no time series.

### D-034. One shared design system for the Cite apps
On 2026-11-25 the approved brief page look (D-033) became the shared Cite design system: `DESIGN.md` (rules, named
"The Calm Control Room") and `design/cite-tokens.css` (every color, radius, shadow, font, and space step as a
`--cite-*` CSS variable). The brief page now takes all its screen colors from the tokens file, and the contrast test
reads that file, so the shared values are tested here. The main action color is the deep navy of the brand mark
(`#173f6b`); links stay the brighter blue. `DESIGN.md` also defines the parts the other apps need and the brief page
does not have: buttons, inputs, the detail panel, tabs, and empty and error states. Each app copies both files
unchanged; a plain copy was chosen over a shared package because four small repositories do not need a release
process. The `.impeccable/design.json` sidecar is not written.

### D-035. Design system v1.1 from the Citetally pilot
The Citetally pilot (2026-11-25) listed 26 gaps in `DESIGN.md` v1.0. Version 1.1 settles each one:
- **Dark theme:** dark values for every color token, applied when the system asks for dark unless the page root has
  `data-theme="light"`; `data-theme="dark"` forces them. The contrast test checks every pair in both themes and
  checks that the two dark blocks hold the same values. Citebrief kept `data-theme="light"`, because the approved
  brief and its print copy are light (changed by D-043).
- **New patterns:** dialog, toast, toggle and filter buttons, small button, read-only input, upload drop zone,
  bottom action bar, a list of items that need attention, and bar lists.
- **New tokens:** neutral pill colors, a danger button hover, an overlay shadow and a scrim, type sizes, control
  heights, and card, tile, and row padding.
- **Rules made clear:** an icon from one inline SVG set may replace the status dot; a wide table may scroll in its
  box or show rows as cards below 48rem; the top bar may hold up to 6 links; the demo notice may be a top-bar pill or
  a footer sentence; merge counts as a danger action; a stripe in a bar is a data mark, not a decorative gradient;
  print adds the address only to external links; an app may keep the breakpoints it already has; and where an app's
  own rules require a text, link, or flow, the app's rules win, with the difference recorded in its decision log.
- **Changed values:** the all-clear panel corner is 6px (a token), not 8px. "The One Shadow Rule" becomes "The Two
  Shadows Rule" (card and overlay).

### D-036. Design system v1.1.1: a darker input border
The Citedesk adoption (its D-118) found that `--cite-input-border` (#8a9099) on `--cite-canvas` has a contrast of
2.92:1 in light, under the 3:1 that WCAG 1.4.11 asks for a control edge. The test checked the pair on Surface only.
v1.1.1 changes the light value to #858b94: 3.12:1 on Canvas and 3.43:1 on Surface. The dark value (#6f7782) already
passes (4.07:1 on Canvas, 3.69:1 on Surface). The contrast test now checks Input Border on Canvas in both themes.
No Citebrief page has an input, so the brief does not change. Each app copies the two files again.

### D-037. Design system v1.1.2: a lighter dark primary
The Citebook adoption (its D-098) found that the dark `--cite-primary` (#2f5f99) on `--cite-surface` has a contrast
of 2.56:1. Primary is also a line color (the current tab, the primary button edge, a focused input), so it needs 3:1.
The test checked Primary only as a background for white text. v1.1.2 changes the dark Primary to #376fb3 (3.25:1 on
Surface, 3.59:1 on Canvas, white text 5.14:1) and the dark Primary Hover to #3b77bf (white text 4.59:1). The light
values already pass. The contrast test now checks Primary on Surface and on Canvas in both themes. Citebrief pins the
light theme, so the brief does not change. Each app copies the two files again.

### D-038. A live read-only snapshot is the input of today's brief
Until 2026-11-29 the sister databases were read one time (BRIEF-23), and the brief was built only from frozen
snapshots and generated days. `python -m citebrief live` now takes a new read-only snapshot of the three sister
databases into `out/live/<date>/` (git-ignored) and builds that day's brief from it (BRIEF-93). This is still a
read-only snapshot in the sense of the charter scope and D-007: each database opens with `mode=ro`, and the sister
repositories do not change. The snapshot tool takes `--out`; its default stays `fixtures/snapshots/`.

- **Old files:** before each live run, the source files in that day folder are removed, so a source that fails
  reads as missing in the brief, not as an older snapshot.
- **Failures:** a missing database, a read error, a contract error, or a missing Citedesk safety module skips that
  source. Only the error class name is printed (logs hold IDs and codes only).
- **Date:** the brief date is today on the machine's clock unless `--date` gives one. The sister apps keep their own
  demo clocks; one clock for all four apps is a later step.

### D-039. The four-app demo uses the real clock
For the demo in which Citedesk, Citebook, Citetally, and the brief run together (BRIEF-94, BRIEF-95), each app needs
the same "now". Citedesk and Citetally always stamp records with the real time, and only Citebook has a demo clock
(`CITEBOOK_DEMO_START`). A demo clock in the other two apps would change two sister repositories, against D-007.
The demo therefore uses the real clock in all four apps: the events are entered on one day, and the brief is built
for the next morning with `python -m citebrief live --date <next day>`.

- **Time limit:** the Citebook calendar has open slots only from 2026-11-09 to 2026-12-05, so the demo must be
  recorded by 2026-12-05. After that date, the recording remains; a new run needs a new Citebook calendar.
- **Own databases:** `live` takes `--citedesk`, `--citebook`, and `--citetally` paths, so the demo week uses its own
  database files and the existing app data does not change.
- **Links:** Citedesk opens the inquiry (`/inquiries/<id>`) and Citetally opens the document review
  (`#/review/<id>`). A Citebook link opened the staff console only; D-042 changes it to open the conversation.

### D-040. An overdue invoice has the "late" fact

Rule M3 includes overdue entries, but the facts gave the same reason ("due by the deadline") for every M3 item. The
model therefore wrote "is due on Wed 11 Mar" for an invoice that was due 8 months earlier. Rule M3 now sets
`late` when the due date is before the brief date, the facts give the reason "The invoice is past its due date.",
and the template sentence says "overdue". The prompt already allows "overdue" only when `late` is true. No rule
ranks by `late`, so the order of "Act today" does not change. The facts change, so the prompt version is now
`brief_v2` (the prompt file text is the same as `brief_v1`). The sealed results stay final for `brief_v1`.

### D-041. The optional CiteCheck adapter is dropped
BRIEF-64 (E7, optional, 5 points) would have added a CiteCheck adapter for the brief. It was dropped on 2026-11-30.
The brief already checks every number, date, and link in code against the computed data (rule 5), and the
evaluation is final for `brief_v1`. An adapter would add a second check path with no new check and more code to
keep. With BRIEF-64 dropped, epic E7 has no open story.

### D-042. A Citebook link opens the conversation
The Citebook staff console routes by conversation (`#/conversation/<id>`), but the brief held only the booking
reference or the action id, so a link opened the console and not the item (D-039). The contract now has an optional
`conversation_id` on bookings and actions (BRIEF-98). The snapshot reads `actions.conversation_id`; a booking takes
the conversation of its latest action. The Citebook link is the base URL plus the conversation ID, with the base
`.../console/#/conversation/`. An item with no conversation (for example a booking from the Citebook seed data) gets
the base alone, which opens the console queue. The field is optional, so the committed snapshots and the generated
days stay valid and the sealed set does not change. The sister repositories do not change (D-007).

### D-043. The brief page follows the system theme
Before the four-app recording, the brief page was the only light page next to three sister apps in the dark theme.
The page root no longer has `data-theme="light"`, so the page uses the dark token values when the system asks for
dark, the same as the sister apps. The contrast test already checks every pair in both themes. The print rules set
every element to black text on no background, so the print copy stays light in both themes.

### D-044. A short footer, with the full settings in Details
The footer showed the prompt version, the model, and every rule setting on one line, for example
`outlier_cents=25000`. A reader of the brief does not need the settings each morning; a reviewer needs them to trace a
sentence (REQ-18). The footer now shows one short line ("Sentences by qwen3:8b (ollama), prompt brief_v2", or
"Sentences from fixed templates, no model"). The full line is in a closed HTML `<details>` element, which needs no
script, so REQ-20 still holds. A printed page cannot open Details, so a print-only copy of the full line shows on
paper. The saved record does not change (BRIEF-102).

### D-045. Times in 12-hour form, prompt `brief_v3`
A reader can take "08:19" for morning or evening. The time facts, the `NOW:` line, the schedule table, the expiry
notes, and the "As of" line now give 12-hour times: "8:19 a.m.", "12:00 p.m." for noon, "12:05 a.m." after midnight.
The facts given to the model changed, so the prompt is a new version: `brief_v3` is `brief_v2` with one rule that
keeps "a.m." or "p.m." with each time. The date and time check already read both forms; a unit test now covers the
12-hour pairs. The development set meets every target with `brief_v3`. The sealed results stay final for `brief_v1`
(BRIEF-101).

### D-046. A schedule row links to its Citebook conversation
"Today's schedule" had no links; only "Act today" items had them. Since D-042, a booking made in a chat carries a
conversation ID. A schedule row with a conversation ID now has an "Open in Citebook (reference)" link: the Citebook
link base + the conversation ID, the same link as a Citebook item. A row with no conversation ID (for example a
booking from seed data) has no link, not a link to the console queue, because the queue does not show that booking.
The link is a plain link, so the page still has no control that sends or changes data (REQ-20) (BRIEF-100).

### D-047. No raw codes in the brief sentences, prompt `brief_v4`
With `brief_v3`, the local model copied Citetally check codes into invoice sentences ("resolve the UNKNOWN_VENDOR and
TOTAL_MATCH issues"), because the facts gave the raw `failed_checks` codes. No check stopped them: a code is not a
number, a date, or a link. Two changes: the facts give each check in owner words from a fixed table in code ("the
vendor is not known") and each status with spaces ("needs review"); and a new check, `RAW_CODE`, fails a sentence
with a word joined by underscores, except an ID of its own item, with one retry and then the template sentence, as
for the other checks. The facts changed, so the prompt is `brief_v4`: `brief_v3` with one rule against codes and
field names. The development set meets every target. The sealed results stay final for `brief_v1` (BRIEF-103).

### D-048. Go-live on 2026-12-01; a README link in a sister repository is allowed
The repository was made public on 2026-12-01 at `8d2a053`, after go-live items 1 to 11 passed (BRIEF-81). Go-live
item 14 asks each sister project to link to Citebrief, but D-007 says that the sister repositories do not change.
D-007 is about code and data: Citebrief reads the sister databases read-only and needs no export. A one-line link
in a sister README changes no code, data, or behavior, so it is allowed. Each sister repository gets the line in its
own commit on a branch, merged by pull request.

### D-049. The final status report is written on the go-live day
`CLAUDE.md` asks for a status report each Friday, and go-live item 16 asked for one on the Friday after go-live
(2026-12-04). Go-live was on 2026-12-01, and no work is left in that week. The final report is therefore
`status/2026-12-01.md`, with its real date, and `RAID.md` was reviewed the same day. A Friday report is written again
only if work starts again.

### D-050. Code checks for copied names and passed dates given as current
RAID R9 named two faults that passed every check: a sentence with a customer's name from the source text ("A customer
named …"), and a passed deadline given as current ("is due by Tue 8 Dec" on 11 Dec). The source records have no name
field; names are only in the free text. Two new checks, with one retry and then the template sentence, as for the
other checks:

- `COPIED_NAME` takes the names that the item's own source text introduces: after "my name is", "this is", "I am",
  "I'm", or "moved by"; a sign-off sentence that is only two or three capitalized words; and the part of an email
  address before the "@". A sentence fails if it has one of those words, or any email address. A list of known names
  was not used, because a real business has no such list; a name with no cue is not found.
- `PASSED_AS_CURRENT` fails a sentence where "due by", "due on", "expires at", "ends at", or "until", not after
  "was", "were", or "past", is followed by a date before the brief date. "The deadline of Tue 8 Dec has passed" is
  correct, so "deadline of" is not a cue.

Both checks ran on the 233 saved model sentences (development and sealed runs). They stop 8 sentences: 3 names and 5
passed dates, which are the faults that R9 lists, and no correct sentence. The retry hints are code, not the prompt
file, so the prompt stays `brief_v4`. The sealed results stay final for `brief_v1` (BRIEF-104).

### D-051. An edge-date set, and a time before its date is paired
Retrospective item 8 and RAID R3: no development day had a due date more than a few days in the past, and the date
check did not pair a time written before its date ("5 p.m. today" for an item due 5 p.m. tomorrow passed). Two
changes (BRIEF-105):

- The day generator has an `--edge-dates` option: planted overdue invoices are due 2 to 120 days before the brief
  date, and duplicate and unusual invoices are due 20 to 60 days ahead. Without the option the generator makes the
  same output as before, so the development set and its hash do not change. A test compares the generated
  development set with the committed files; the committed files have no `conversation_id` field (added in BRIEF-98),
  so the comparison leaves that field out.
- A new set, `eval/sets/edge`: 16 days from 20 Dec 2026 to 4 Jan 2027, seed 115, 4 of each planted type. The seed
  was chosen so that two overdue invoices fall on January days with due dates in the year before. The set is a
  tuning set like the development set, not a sealed set. A separate set keeps the development hash and every earlier
  development report valid.
- The date parser pairs a clock time right before a date ("5 p.m. on Wed 25 Nov", "8:19 a.m. today"), as it pairs a
  time right after one. A time after a comma is not paired with the next date, because in "Wed 25 Nov, 17:00, 26 Nov"
  the time belongs to the date before it.

On the 233 saved model sentences the pairing stops no new sentence. The edge set meets every target with no model
and with `qwen3:8b` (`brief_v4`).

### D-052. Sample pages and screenshots are tracked in the repository
A reader had to clone the repository and install Python and Ollama to see a brief, and the demo recordings show
the page before D-044 to D-047. The three demo days (`docs/DEMO_SCRIPT.md`) are now built with the current code
into `docs/samples/`, with each page's JSON record and one screenshot of each, and the README shows the screenshots
(BRIEF-107). The item links use reserved `.example` addresses: a local address such as `127.0.0.1` does not work for a
reader and shows a machine detail. The screenshots show the dark theme, because the page follows the system setting
(D-043). The pages are build output; they are built again by hand after a page or prompt change, and the README text
names the build date. GitHub shows an HTML file as source code, so a reader downloads a page to open it.

### D-053. The README shows real check failures, without the rejected sentence
The README said that code checks each model sentence but showed no case where a check stopped one. A "Checks in
action" section now follows "Sample briefs" (BRIEF-108). The run records and logs keep item IDs and check codes only
(rule 10), so no saved file holds a sentence that a live model wrote and a check stopped. The section therefore has
one full example (wrong sentence, check code, page text) from the 2026-11-24 sample, marked as prepared replies
(`fixtures/fake/blocked-number.json`), and a table of every check failure in the local run records (`eval/runs/`):
run, day, item, check code, and the text on the page after the retry or the template. The run records are not
tracked, so the table has no links. A change that keeps the rejected sentence in the record was not made, because
the record would then hold model text built from source text.
