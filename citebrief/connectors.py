"""Read each source file of a day folder into BriefItems (E3).

A missing or broken file gives a SourceStatus and no items; it never stops the brief (REQ-05).
Connectors copy fields only. They do not rank.
"""

from dataclasses import dataclass, field
from pathlib import Path

from pydantic import ValidationError

from citebrief.config import Settings
from citebrief.contracts import CitebookFile, CitedeskFile, CitetallyFile
from citebrief.items import BriefItem, Source, SourceStatus

SourceFile = CitedeskFile | CitebookFile | CitetallyFile
MODELS: dict[Source, type[SourceFile]] = {
    "citedesk": CitedeskFile,
    "citebook": CitebookFile,
    "citetally": CitetallyFile,
}


@dataclass
class Collected:
    items: list[BriefItem] = field(default_factory=list)
    statuses: list[SourceStatus] = field(default_factory=list)
    citedesk: CitedeskFile | None = None
    citebook: CitebookFile | None = None
    citetally: CitetallyFile | None = None

    @property
    def missing(self) -> list[Source]:
        return [s.name for s in self.statuses if s.state != "ok"]


def read_source(day_dir: Path, source: Source) -> tuple[SourceFile | None, SourceStatus]:
    path = day_dir / f"{source}.json"
    if not path.exists():
        return None, SourceStatus(name=source, state="missing")
    try:
        data = MODELS[source].model_validate_json(path.read_bytes())
    except ValidationError:
        return None, SourceStatus(name=source, state="broken", error_code="CONTRACT_INVALID")
    except OSError:
        return None, SourceStatus(name=source, state="broken", error_code="READ_FAILED")
    return data, SourceStatus(name=source, state="ok")


def citedesk_items(data: CitedeskFile, settings: Settings) -> list[BriefItem]:
    return [
        BriefItem(
            source="citedesk",
            source_id=q.id,
            kind="inquiry",
            received_at=q.received_at,
            amount_cents=None,
            flags=list(q.escalation_reasons),
            record=q,
            text=q.text,
            link=settings.link("citedesk", q.id),
        )
        for q in data.inquiries
    ]


def citebook_items(data: CitebookFile, settings: Settings) -> list[BriefItem]:
    bookings = [
        BriefItem(
            source="citebook",
            source_id=b.reference,
            kind="booking",
            received_at=b.created_at,
            amount_cents=None,
            flags=[],
            record=b,
            text=None,
            link=settings.link("citebook", b.conversation_id or ""),
        )
        for b in data.bookings
    ]
    actions = [
        BriefItem(
            source="citebook",
            source_id=a.id,
            kind="action",
            received_at=a.created_at,
            amount_cents=None,
            flags=[a.escalation_reason] if a.escalation_reason else [],
            record=a,
            text=a.text,
            link=settings.link("citebook", a.conversation_id or ""),
        )
        for a in data.actions
    ]
    return bookings + actions


def citetally_items(data: CitetallyFile, settings: Settings) -> list[BriefItem]:
    return [
        BriefItem(
            source="citetally",
            source_id=e.document_id,
            kind="entry",
            received_at=e.received_at,
            amount_cents=e.total_cents,
            flags=list(e.failed_checks),
            record=e,
            text=None,
            link=settings.link("citetally", e.document_id),
        )
        for e in data.entries
    ]


def collect(day_dir: Path, settings: Settings) -> Collected:
    out = Collected()
    for source in MODELS:
        data, status = read_source(day_dir, source)
        out.statuses.append(status)
        if isinstance(data, CitedeskFile):
            out.citedesk = data
            out.items += citedesk_items(data, settings)
        elif isinstance(data, CitebookFile):
            out.citebook = data
            out.items += citebook_items(data, settings)
        elif isinstance(data, CitetallyFile):
            out.citetally = data
            out.items += citetally_items(data, settings)
    return out
