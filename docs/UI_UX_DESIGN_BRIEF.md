# UI/UX Design Brief: Citebrief

Version 1.1 (E8; dashboard layout D-033). Sources: docs/REQUIREMENTS.md Section 3 and REQ-08 to REQ-11, REQ-20 to
REQ-22, REQ-25 to REQ-28; docs/CLIENT_BRIEF.md.

## 1. Who it is for and what the page must do

The owner of Kestrel Hollow Plumbing reads the brief once each morning, often on a phone, sometimes on paper. The
page answers one question: "What needs my attention today?" In under two minutes the owner must know which items need
action, in which order, and where to open each one. The page only informs. It takes no action.

## 2. Pages

### 2.1 Brief (one page for each date: `out/briefs/YYYY-MM-DD.html`)

From top to bottom (requirements Section 3):

1. **Top bar and header.** A top bar with the product name "Citebrief", a "Demo data" label, and a navigation link
   "All briefs". (No previous and next links: a page built today cannot know later dates.) Under it, "Morning brief",
   the full date ("Tuesday 24 November 2026"), and "As of 06:00".
2. **Warnings** (only when needed). The warning banner when any sentence is template text (REQ-15), and one line for
   each missing or broken source (REQ-05).
3. **Summary tiles.** Four figures from code: Act today, Safety, Jobs today ("Closed" on a closed day), and New
   inquiries. A missing source shows "Missing", never 0. The Safety tile is tinted only when its value is above 0.
4. **Act today.** A numbered list in rank order. Each item: a group label (Safety, Money, Deadline), one or two
   sentences, the fixed gas or CO line where it applies (S2), and a link "Open in Citedesk (INQ-1042)". Then the
   overflow line. On a day with no item, one line of fixed text (REQ-16).
5. **Today's schedule.** A table: Start, Job, Area, Status, with at most 10 rows and "N more jobs in Citebook". On a
   closed day, "Closed today". Under the table, holds and staff actions that expire after today's close, with times.
6. **Sources.** One line for each source: its name and "Loaded", "Missing", or "Broken", as a word and a colored dot. This is
   a card title, not a section heading, so the three brief sections stay as REQ-08 gives them.
7. **Since yesterday.** A short list of counts and totals, then the fixed instruction-text lines (REQ-11).
8. **Footer.** "Synthetic data. This page takes no action." The prompt version, the model, and the rule settings.

### 2.2 All briefs (`out/briefs/index.html`)

A list of the stored briefs, newest first. Each line: the date as a link, and "N items to act on", "Nothing needs
action", or "Source missing". This is how the owner chooses a past date (REQ-27). No search, no form.

## 3. Visual direction

- Status-page dashboard: white cards with a thin border and a soft shadow on a light grey page, at most 72 rem wide.
  On a wide screen, "Act today" and "Today's schedule" are in the main column, and Sources and "Since yesterday" in a
  side column; on a phone, one column. System fonts. No charts: the brief has no time series to show.
- The group label has a word and a color; color is never the only signal.
- Safety items come first and carry the "Safety" label; no animation, no icons that need loading.
- Figures and times use tabular numerals in the schedule table.
- No button, form, script, or input anywhere (REQ-20).

## 4. Copy

All fixed text comes from `citebrief/template.py`. The page adds only headings and labels:

| Place | Text |
|---|---|
| Title | Morning brief |
| As-of | As of 06:00 |
| Demo label | Demo data |
| Top bar | Citebrief |
| Tiles | Act today; Safety; Jobs today; New inquiries; Closed; Missing |
| Sources card | Sources; Loaded; Missing; Broken |
| Sections | Act today; Today's schedule; Since yesterday |
| Link | Open in <Source> (<ID>) |
| Notes heading | Expires after today's close |
| Footer | Synthetic data. This page takes no action. |

## 5. Accessibility (REQ-28)

- Every text and label color has a contrast ratio of 4.5:1 or more on its background; a test checks each pair.
- Keyboard: links are the only focusable items; each shows a visible 3 px focus outline.
- Headings in order (one h1, then h2 for each section); the schedule table has a caption and header cells.
- At 360 px width there is no horizontal page scroll; the schedule table scrolls inside its own box if needed.
- The page language is set, and reduced motion needs nothing because nothing moves.

## 6. Print (REQ-22, REQ-26)

Black text on white, one column, no shadows, no navigation, no colored backgrounds (labels keep their words), each
link followed by its address. A normal day fits on one A4 or Letter page.
