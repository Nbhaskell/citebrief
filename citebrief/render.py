"""Stage 6: write the brief page and the list of all briefs (TRD Section 4.6, E8).

Jinja2 runs with autoescape on for every template, so model text and every other value is written
as text, never as HTML (REQ-21). The CSS is put inside each page, so each page is one file that
opens and prints on its own. The pages have no form, script, or button (REQ-20).
"""

import datetime as dt
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

from citebrief.clock import TZ
from citebrief.compute import DayResult
from citebrief.record import BriefRecord
from citebrief.template import (
    CLOSED_TODAY,
    GAS_CO_LINE,
    SOURCE_NAMES,
    WARNING_BANNER,
    more_jobs_line,
    overflow_line,
    since_lines,
    source_line,
)
from citebrief.writer import clock_12, format_time

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
TOKENS = Path(__file__).resolve().parent.parent / "design" / "cite-tokens.css"
LABELS = {"safety": "Safety", "money": "Money", "deadline": "Deadline"}

_env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True, keep_trailing_newline=True)


def date_long(day: dt.date) -> str:
    return f"{day:%A} {day.day} {day:%B} {day:%Y}"


def _css() -> Markup:
    """Our own style sheets (shared tokens, then the page rules), not source data.

    They are the one value that is not escaped.
    """
    sheets = (TOKENS, TEMPLATES / "brief.css")
    return Markup("\n".join(p.read_text(encoding="utf-8") for p in sheets))


def item_name(key: str) -> str:
    source, ident = key.split(":", 1)
    return f"{SOURCE_NAMES[source]} {ident}"


def link_text(key: str) -> str:
    source, ident = key.split(":", 1)
    return f"Open in {SOURCE_NAMES[source]} ({ident})"


def _tiles(record: BriefRecord, day: DayResult) -> list[dict[str, Any]]:
    """The four figures at the top of the page, all from code.

    A missing source shows "Missing", never 0.
    """
    missing = day.missing_sources
    safety = sum(1 for i in record.act_today if i.group == "safety")
    if "citebook" in missing:
        jobs: str | int = "Missing"
    elif day.schedule.closed:
        jobs = "Closed"
    else:
        jobs = len(day.schedule.rows) + day.schedule.more_jobs
    inquiries = "Missing" if "citedesk" in missing else day.since.new_inquiries
    return [
        {"label": "Act today", "value": len(record.act_today), "tone": "deadline"},
        {"label": "Safety", "value": safety, "tone": "safety"},
        {"label": "Jobs today", "value": jobs, "tone": ""},
        {"label": "New inquiries", "value": inquiries, "tone": ""},
    ]


def _sources(record: BriefRecord) -> list[dict[str, str]]:
    return [
        {
            "name": SOURCE_NAMES[s.name],
            "state": "ok" if s.state == "ok" else "missing",
            "text": "Loaded" if s.state == "ok" else s.state.capitalize(),
        }
        for s in record.sources
    ]


def brief_context(record: BriefRecord, day: DayResult) -> dict[str, Any]:
    warnings = [WARNING_BANNER] if record.warning else []
    warnings += [
        line for s in record.sources if (line := source_line(s.name, s.state, s.error_code))
    ]
    rules = record.settings["rules"]
    return {
        "css": _css(),
        "date_long": date_long(record.brief_date),
        "warnings": warnings,
        "tiles": _tiles(record, day),
        "sources": _sources(record),
        "items": [
            {
                "group": i.group,
                "label": LABELS[i.group],
                "text": i.text,
                "gas_co": i.gas_co,
                "link": i.link,
                "link_text": link_text(i.item),
            }
            for i in record.act_today
        ],
        "gas_co_line": GAS_CO_LINE,
        "overflow": overflow_line(record.overflow),
        "empty_text": record.act_today_empty_text,
        "closed": day.schedule.closed,
        "closed_text": CLOSED_TODAY,
        "rows": [
            {
                "start": clock_12(r.starts_at.astimezone(TZ)),
                "job": r.service_name,
                "area": r.area or "",
                "status": r.status,
                # no conversation, no link: the console queue would not show this booking (D-046)
                "link": rules["link_base_citebook"] + r.conversation_id
                if r.conversation_id
                else None,
                "link_text": link_text(f"citebook:{r.reference}"),
            }
            for r in day.schedule.rows
        ],
        "more_jobs": more_jobs_line(day.schedule.more_jobs),
        "notes": [
            {"key": item_name(n.key), "time": format_time(n.expires_at)} for n in day.schedule.notes
        ],
        "since": since_lines(day.since, day.missing_sources),
        "prompt_version": record.prompt_version,
        "model": f"{record.provider} {record.model}" if record.model_called else "none",
        "made_by": (  # the short footer line; the full line is in Details (D-044)
            f"Sentences by {record.model} ({record.provider}), prompt {record.prompt_version}"
            if record.model_called
            else "Sentences from fixed templates, no model"
        ),
        "settings": ", ".join(f"{k}={v}" for k, v in rules.items() if not k.startswith("link_")),
    }


def render_brief(record: BriefRecord, day: DayResult) -> str:
    return _env.get_template("brief.html.j2").render(brief_context(record, day))


def _summary(record: BriefRecord) -> tuple[str, str]:
    """The index line for one brief, and its tone for the style sheet."""
    if record.act_today:
        n = len(record.act_today)
        return (f"{n} item to act on" if n == 1 else f"{n} items to act on"), "act"
    if any(s.state != "ok" for s in record.sources):
        return "Source missing", "missing"
    return "Nothing needs action", "clear"


def render_index(out_dir: Path) -> str:
    """The list of every brief record in `out_dir`, newest first (REQ-27)."""
    records = [
        BriefRecord.model_validate_json(p.read_text(encoding="utf-8"))
        for p in out_dir.glob("????-??-??.json")
    ]
    briefs = []
    for r in sorted(records, key=lambda r: r.brief_date, reverse=True):
        summary, tone = _summary(r)
        briefs.append(
            {
                "file": f"{r.brief_date.isoformat()}.html",
                "date_long": date_long(r.brief_date),
                "summary": summary,
                "tone": tone,
            }
        )
    return _env.get_template("index.html.j2").render(css=_css(), briefs=briefs)
