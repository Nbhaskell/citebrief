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
from citebrief.writer import format_time

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
LABELS = {"safety": "Safety", "money": "Money", "deadline": "Deadline"}

_env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True, keep_trailing_newline=True)


def date_long(day: dt.date) -> str:
    return f"{day:%A} {day.day} {day:%B} {day:%Y}"


def _css() -> Markup:
    """Our own style sheet, not source data, so it is the one value that is not escaped."""
    return Markup((TEMPLATES / "brief.css").read_text(encoding="utf-8"))


def item_name(key: str) -> str:
    source, ident = key.split(":", 1)
    return f"{SOURCE_NAMES[source]} {ident}"


def link_text(key: str) -> str:
    source, ident = key.split(":", 1)
    return f"Open in {SOURCE_NAMES[source]} ({ident})"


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
                "start": r.starts_at.astimezone(TZ).strftime("%H:%M"),
                "job": r.service_name,
                "area": r.area or "",
                "status": r.status,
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
        "settings": ", ".join(f"{k}={v}" for k, v in rules.items() if not k.startswith("link_")),
    }


def render_brief(record: BriefRecord, day: DayResult) -> str:
    return _env.get_template("brief.html.j2").render(brief_context(record, day))


def _summary(record: BriefRecord) -> str:
    if record.act_today:
        n = len(record.act_today)
        return f"{n} item to act on" if n == 1 else f"{n} items to act on"
    missing = [s for s in record.sources if s.state != "ok"]
    return "Source missing" if missing else "Nothing needs action"


def render_index(out_dir: Path) -> str:
    """The list of every brief record in `out_dir`, newest first (REQ-27)."""
    records = [
        BriefRecord.model_validate_json(p.read_text(encoding="utf-8"))
        for p in out_dir.glob("????-??-??.json")
    ]
    briefs = [
        {
            "file": f"{r.brief_date.isoformat()}.html",
            "date_long": date_long(r.brief_date),
            "summary": _summary(r),
        }
        for r in sorted(records, key=lambda r: r.brief_date, reverse=True)
    ]
    return _env.get_template("index.html.j2").render(css=_css(), briefs=briefs)
