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
