# Demo script (BRIEF-80)

A recording of about 60 seconds. It shows three briefs from the development set: one normal day, one day where a
code check blocks a wrong number, and one quiet day (E10 acceptance). All data is synthetic.

## Before recording

1. Do the setup in `README.md`. Fill the three `CITEBRIEF_LINK_BASE_*` settings in `.env` with the local values in
   `.env.example`. Keep the hosted model off (`CITEBRIEF_ALLOW_HOSTED=false`).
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

   If the server already runs, reload the page after each build.
5. Close other windows and tabs. Hide the browser bookmarks bar (Ctrl+Shift+B). Make sure that no file path, key, or email address shows on the screen. Keep the
   terminals out of the recorded area: their paths show the Windows user folder. Turn on "Do not disturb", and use a
   browser window with no personal profile and no bookmarks bar.
6. Do not click the item links in this recording: the sister apps do not run, and the generated days have no
   Citebook conversation, so a Citebook link opens the console queue (D-042).

If Ollama is not available, add `--no-model` to the first command. The page then shows template text for the
normal day; say so in the recording.

## Script

| Time | Screen | Words |
|---|---|---|
| 0:00 to 0:10 | The list of briefs (`index.html`) | "Citebrief answers one question for a small plumbing business: what needs attention today? It reads three synthetic snapshots and writes a one-page brief each morning." |
| 0:10 to 0:30 | Monday 14 December 2026 | "Code ranks the items: safety first, then money, then deadlines. Here two deadlines need action: a quote reply that is late, and a booking hold that expires at 8:19 in the morning. A local model writes the sentences. Each link opens the item in its own app. Below are today's jobs and the counts since yesterday." |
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
`CITEBOOK_DEMO_START` value from `.env` must not be used here, because it starts the clock on 9 November. Skip the
seed command when `data/demo-week.db` already holds the demo events: `--fresh` deletes the booking.

```powershell
$env:CITEBOOK_DB_PATH = 'data/demo-week.db'; .\.venv\Scripts\python.exe -m tools.seed_db --fresh
```

```powershell
$env:CITEBOOK_DB_PATH = 'data/demo-week.db'; $env:CITEBOOK_DEMO_START = (Get-Date).ToString('o'); .\.venv\Scripts\python.exe -m citebook
```

If the recording is made after day 2, set the clock to 07:00 on day 2 in place of the real time (for example
`$env:CITEBOOK_DEMO_START = '2026-11-30T07:00:00-08:00'`), so the console calendar shows the booking as today's job.
The 2026-12-01 recording used this value.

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

Serve the folder on a second port, so the address bar shows no file path, and open
`http://127.0.0.1:8766/<day 2>.html`:

```powershell
python -m http.server 8766 --bind 127.0.0.1 --directory out/demo-week
```

Before recording, open each item once: `http://127.0.0.1:5174/inquiries/<id>`, `http://127.0.0.1:5175/#/review/<id>`,
and `http://127.0.0.1:5176/console/#/calendar`.

### What the brief shows (events on 2026-11-29, brief for 2026-11-30)

- **Act today:** the Citedesk emergency first (safety), then five Citetally invoices that are past due (money), and
  three more in the overflow line. The Citedesk link opens the inquiry and the Citetally links open the document
  review. A Citebook link opens the conversation (D-042); no Citebook item is in "Act today" on this day.
- **Today's schedule:** 08:00, drain cleaning, Millrace, confirmed.
- **Since yesterday:** 1 new inquiry, 1 new booking, 9 invoices received.
- **Model text:** with the local model and prompt `brief_v2`, every sentence passed the code checks on the first try,
  with no warning (build of 2026-11-30). The first build, on 2026-11-29, failed the date check on all five invoice
  sentences and showed the warning: the check read "Wed 11 Mar" as a date in 2027. BRIEF-96 fixed the check, and
  BRIEF-97 added the overdue reason (D-040).

### Script (about 75 seconds)

| Time | Screen | Words |
|---|---|---|
| 0:00 to 0:15 | The brief for 2026-11-30 | "Four apps run on this machine. Yesterday a customer reported a ceiling leak, a customer booked a drain cleaning, and nine invoices came in. This morning's brief reads all three apps, read-only." |
| 0:15 to 0:30 | "Act today", first item; then **Open in Citedesk** | "Safety comes first. The leak report hasn't had a reply in over 30 minutes. The link opens the report in Citedesk." Go back. |
| 0:30 to 0:45 | An invoice item; then **Open in Citetally** | "Then money: five invoices are past due. Code ranks them and checks every date; a model writes the sentences. The link opens the review in Citetally." Go back. |
| 0:45 to 1:05 | "Today's schedule"; then the Citebook console calendar | "The booking from yesterday is on today's schedule, at 8 in the morning in Millrace." Go back. |
| 1:05 to 1:15 | The page footer | "The brief takes no action. It sends nothing and changes nothing." |

Stop each app with Ctrl+C after the recording. The "After recording" checks above apply to this recording too.

## Sample pages in the repository (BRIEF-107, D-052)

The README shows the same three days as static pages in `docs/samples/`. Build them again after a page or prompt
change, with `.example` link bases so that no local address is in a public file:

```powershell
$env:CITEBRIEF_LINK_BASE_CITEDESK = "https://citedesk.example/inquiries/"; $env:CITEBRIEF_LINK_BASE_CITEBOOK = "https://citebook.example/console/#/conversation/"; $env:CITEBRIEF_LINK_BASE_CITETALLY = "https://citetally.example/#/review/"
```

Then run the three build commands from "Before recording" step 3 with `--out docs/samples` in place of
`--out out/demo`. Take one screenshot of each page, 1000 pixels wide, into `docs/samples/img/`, with Edge in headless
mode (a separate profile folder, so a running Edge window is not used):

```powershell
& "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" --headless=new --hide-scrollbars --user-data-dir="$env:TEMP\citebrief-shot" --window-size=1000,1000 --screenshot="$PWD\docs\samples\img\2026-12-14.png" "$PWD\docs\samples\2026-12-14.html"
```

Look at each screenshot before a commit, and update the README text if a sentence changed.
