# Demo script (BRIEF-80)

A recording of about 60 seconds. It shows three briefs from the development set: one normal day, one day where a
code check blocks a wrong number, and one quiet day (E10 acceptance). All data is synthetic.

## Before recording

1. Do the setup in `README.md`. Fill the three `CITEBRIEF_LINK_BASE_*` settings in `.env`.
2. Start Ollama with `qwen3:8b` (for the normal day only).
3. Build the three briefs into one demo folder:

```powershell
python -m citebrief build --day eval/sets/dev/2026-12-14 --out out/demo
```

```powershell
$env:CITEBRIEF_MODEL_PROVIDER = "fake"; $env:CITEBRIEF_FAKE_REPLIES = "fixtures/fake/blocked-number.json"; python -m citebrief build --day eval/sets/dev/2026-11-24 --out out/demo; Remove-Item Env:CITEBRIEF_MODEL_PROVIDER, Env:CITEBRIEF_FAKE_REPLIES
```

```powershell
python -m citebrief build --day eval/sets/dev/2026-11-26 --out out/demo --no-model
```

4. Serve the folder and open `http://127.0.0.1:8765/` in a browser:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory out/demo
```

5. Close other windows and tabs. Make sure that no file path, key, or email address shows on the screen.

If Ollama is not available, add `--no-model` to the first command. The page then shows template text for the
normal day; say so in the recording.

## Script

| Time | Screen | Words |
|---|---|---|
| 0:00 to 0:10 | The list of briefs (`index.html`) | "Citebrief answers one question for a small plumbing business: what needs attention today? It reads three synthetic snapshots and writes a one-page brief each morning." |
| 0:10 to 0:30 | Monday 14 December 2026 | "Code ranks the items: safety first, then money, then deadlines. Here two deadlines need action: a quote reply that is late, and a booking hold that expires at 08:19. A local model writes the sentences. Each link opens the item in its own app. Below are today's jobs and the counts since yesterday." |
| 0:30 to 0:48 | Tuesday 24 November 2026 | "Code checks every number, date, and link in each sentence. Here the model gave an invoice amount that is wrong. The check found it, the retry gave the same error, so the page uses a fixed template sentence and shows this warning." Point to the banner, then to the sentence. |
| 0:48 to 0:58 | Thursday 26 November 2026 | "On a quiet day the text comes from code, not from a model: nothing needs action today." |
| 0:58 to 1:00 | The page footer | "The brief takes no action. It sends nothing and changes nothing." |

## After recording

- Watch the full recording. Check each frame for file paths, keys, email addresses, and real names.
- Store the recording outside the repository, or add it only after the check (`docs/COMPLIANCE.md` Section 5,
  "Screenshots and recordings").
- The blocked-number day uses prepared replies (`fixtures/fake/blocked-number.json`), not a live model. The
  recording says that a check blocked a wrong number; it does not claim that the model made this error on that day.

## Four apps together (BRIEF-95, D-039)

A second demo: an event in each sister app shows up in the next morning's brief. It uses the real clock, so record
it by 2026-12-05 (the last day of the Citebook calendar). Each app uses its own new database file
(`data/demo-week.db`), so its other data does not change. All people, addresses, and phone numbers are invented.

### Start the apps (one terminal for each command; Ollama must be running)

In `citedesk` (starts rag-project, the API on 8100, and the web app on 5174):

```powershell
$env:CITEDESK_DB_PATH = 'data/demo-week.db'; .\.venv\Scripts\python.exe -m tools.start
```

In `citeBook`, seed the demo database once, then start the API on 8300 with its clock at the real time. The
`CITEBOOK_DEMO_START` value from `.env` must not be used here, because it starts the clock on 9 November:

```powershell
$env:CITEBOOK_DB_PATH = 'data/demo-week.db'; .\.venv\Scripts\python.exe -m tools.seed_db --fresh
```

```powershell
$env:CITEBOOK_DB_PATH = 'data/demo-week.db'; $env:CITEBOOK_DEMO_START = (Get-Date).ToString('o'); .\.venv\Scripts\python.exe -m citebook
```

```powershell
npm --prefix web run dev
```

In `citeTally` (API on 8200, web app on 5175):

```powershell
$env:CITETALLY_DB_PATH = 'data/demo-week.db'; .\.venv\Scripts\python.exe -m citetally
```

```powershell
npm --prefix web run dev
```

### Make the events (on day 1)

1. **Citedesk:** send one emergency inquiry. Citedesk screens it and escalates it as `HEALTH_SAFETY`. Leave it
   without a reply.

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8100/api/inquiries -ContentType 'application/json' -Body '{"channel":"web_form","sender_name":"Dana Example","subject":"Water coming through the kitchen ceiling","body":"Water is dripping through the kitchen ceiling under the upstairs bathroom and it is getting worse. Can someone come today?"}'
```

2. **Citebook:** open `http://127.0.0.1:5176/` and book drain cleaning for the next morning in the chat widget
   (for example: new customer, ZIP 00012, phone 555-0142). Press **Confirm** on the card. Then open
   `http://127.0.0.1:5176/console/` and approve the hold. Only a confirmed booking shows in the brief's schedule.
3. **Citetally:** open `http://127.0.0.1:5175` and press **Load demo documents**. Wait until all 12 documents are read.

### Build the next morning's brief

Set the three link bases in `.env` (see `.env.example`), then, in `citeBrief`:

```powershell
python -m citebrief live --date 2026-11-30 --out out/demo-week --citedesk ..\citedesk\data\demo-week.db --citebook ..\citeBook\data\demo-week.db --citetally ..\citeTally\data\demo-week.db
```

Use the date of day 2 in `--date`. The brief is built as at 06:00 on that date.

### What the brief shows (run on 2026-11-29 for 2026-11-30)

- **Act today:** the Citedesk emergency first (safety), then five Citetally invoices that are due soon or overdue
  (money), and three more in the overflow line. The Citedesk link opens the inquiry; the Citetally links open the
  document review; a Citebook link opens the console only (D-039).
- **Today's schedule:** 08:00, drain cleaning, Millrace, confirmed.
- **Since yesterday:** 1 new inquiry, 1 new booking, 9 invoices received.
- **Code checks at work:** with the local model, all five invoice sentences failed the date check twice, so the page
  used template text for them and showed the warning (REQ-15). The safety sentence passed.
