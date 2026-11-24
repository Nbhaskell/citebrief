# Application Flow: Citebrief

Version 1.0 (E8). The detail of each stage is in docs/TRD.md Section 4.

## 1. Actors

| Actor | Does |
|---|---|
| Owner (simulated) | Opens the page each morning, reads it, and opens items in the source tools. |
| Scheduler or operator | Runs `python -m citebrief build --day <folder>` once each morning. |
| Source tools (Citedesk, Citebook, Citetally) | Provide read-only snapshots. They are never changed by the brief. |
| Model (local `qwen3:8b`, or hosted when enabled) | Writes the "Act today" sentences only. |

## 2. End-to-end flow

```
snapshots ──> collect ──> compute ──> rank ──> write (model) ──> check ──> retry once ──> template text
                                                                     │
                                                                     └──> render: YYYY-MM-DD.html, YYYY-MM-DD.json, index.html
```

1. **Collect.** Read each source file; a missing or broken file becomes a warning line, and the brief still builds.
2. **Compute and rank.** Code applies the rules (safety, money, deadline) and the limit of 5.
3. **Write.** If "Act today" has items, the model writes one or two sentences for each. If not, code gives the
   fixed text, and the model is not called.
4. **Check.** Code checks each number, date, link, item, and urgent word. A failed answer gets one retry; an item
   that fails twice gets its template sentence, and the page shows the warning banner.
5. **Render.** Code writes the page, the JSON record, and the list of all briefs.

## 3. Screen map

```
index.html (All briefs)
  └── YYYY-MM-DD.html (one brief)
        ├── "All briefs" ──> index.html
        └── "Open in <Source> (<ID>)" ──> the item in its source tool (a new page, outside the brief)
```

## 4. Edge cases

| Case | Page shows |
|---|---|
| Quiet day | "Nothing needs action today" under "Act today" |
| A source missing, and nothing else to act on | "Nothing urgent in the sources that loaded. <Source> data is missing.", plus the warning line |
| Closed day | "Closed today" under "Today's schedule"; "Act today" still shows any item |
| A sentence failed its checks twice | The template sentence for that item, and the warning banner |
| Model not reachable | Template sentences for all items, and the warning banner |
| More than 5 non-safety items | 5 items, then "N more items in the source tools" |
| More than 10 jobs | 10 rows, then "N more jobs in Citebook" |
| Source text with HTML or instructions | Never shown; the model text is shown as plain text |
