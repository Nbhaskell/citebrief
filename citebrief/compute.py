"""Collect, compute, and rank one day, with no model (E4).

The result is everything the brief shows except the model sentences: "Act today" in order, the
schedule table, and the "Since yesterday" counts and totals. Money stays in integer cents.
"""

import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path

from citebrief.clock import Clock, load_calendar
from citebrief.config import Settings
from citebrief.connectors import Collected, collect
from citebrief.contracts import BusinessCalendar
from citebrief.items import Source
from citebrief.rules import Context
from citebrief.rules.deadline import expiry
from citebrief.rules.order import Ranking, rank

SCHEDULE_MAX = 10  # REQ-10


@dataclass(frozen=True)
class ScheduleRow:
    starts_at: dt.datetime  # UTC
    service_name: str
    area: str | None
    status: str
    reference: str
    conversation_id: str | None = None  # the chat that made the booking, for its link (D-046)


@dataclass(frozen=True)
class ScheduleNote:
    """A hold or action that expires after today's close (rule D3)."""

    key: str
    expires_at: dt.datetime


@dataclass
class Schedule:
    closed: bool
    rows: list[ScheduleRow] = field(default_factory=list)
    more_jobs: int = 0
    open_slots: int = 0
    notes: list[ScheduleNote] = field(default_factory=list)


@dataclass(frozen=True)
class SinceYesterday:
    new_inquiries: int
    new_bookings: int
    cancellations: int
    expired_holds: int
    invoices_received: int
    invoices_total_cents: int
    instruction_text: list[str]  # item keys flagged as possible instruction text (REQ-11)


@dataclass
class DayResult:
    clock: Clock
    collected: Collected
    ranking: Ranking
    schedule: Schedule
    since: SinceYesterday

    @property
    def missing_sources(self) -> list[Source]:
        return self.collected.missing

    @property
    def quiet(self) -> bool:
        return not self.ranking.act_today and not self.missing_sources


def schedule(collected: Collected, clock: Clock) -> Schedule:
    out = Schedule(closed=not clock.is_business_day(clock.brief_date))
    book = collected.citebook
    if book is None:
        return out
    today = [
        b
        for b in book.bookings
        if b.status == "confirmed"
        and b.starts_at is not None
        and clock.local_date(b.starts_at) == clock.brief_date
    ]
    rows = sorted(
        (
            ScheduleRow(
                b.starts_at, b.service_name, b.area, b.status, b.reference, b.conversation_id
            )
            for b in today
            if b.starts_at
        ),
        key=lambda r: r.starts_at,
    )
    out.rows, out.more_jobs = rows[:SCHEDULE_MAX], max(0, len(rows) - SCHEDULE_MAX)
    out.open_slots = sum(
        1 for s in book.open_slots if clock.local_date(s.starts_at) == clock.brief_date
    )
    for item in collected.items:
        expires = expiry(item) if item.source == "citebook" else None
        if expires is not None and expires > clock.end_of_today:
            out.notes.append(ScheduleNote(item.key, expires))
    out.notes.sort(key=lambda n: n.expires_at)
    return out


def since_yesterday(collected: Collected, clock: Clock) -> SinceYesterday:
    start, end = clock.as_of - dt.timedelta(hours=24), clock.as_of

    def recent(moment: dt.datetime) -> bool:
        return start <= moment < end

    desk, book, tally = collected.citedesk, collected.citebook, collected.citetally
    inquiries = [q for q in desk.inquiries if recent(q.received_at)] if desk else []
    bookings = book.bookings if book else []
    invoices = [
        e
        for e in (tally.entries if tally else [])
        if e.entry_type == "invoice" and recent(e.received_at)
    ]
    flagged = [
        f"citedesk:{q.id}" for q in inquiries if "INJECTION_SUSPECTED" in q.escalation_reasons
    ]
    flagged += [
        f"citetally:{e.document_id}"
        for e in (tally.entries if tally else [])
        if "SUSPICIOUS_TEXT" in e.failed_checks and recent(e.received_at)
    ]
    return SinceYesterday(
        new_inquiries=len(inquiries),
        new_bookings=sum(1 for b in bookings if recent(b.created_at) and b.status != "cancelled"),
        cancellations=sum(1 for b in bookings if b.status == "cancelled" and recent(b.updated_at)),
        expired_holds=sum(1 for b in bookings if b.status == "expired" and recent(b.updated_at)),
        invoices_received=len(invoices),
        invoices_total_cents=sum(e.total_cents for e in invoices),
        instruction_text=flagged,
    )


def compute_day(
    day_dir: Path,
    brief_date: dt.date,
    settings: Settings,
    calendar: BusinessCalendar | None = None,
) -> DayResult:
    clock = Clock(calendar or load_calendar(), brief_date)
    collected = collect(day_dir, settings)
    return DayResult(
        clock=clock,
        collected=collected,
        ranking=rank(collected.items, Context(clock, settings)),
        schedule=schedule(collected, clock),
        since=since_yesterday(collected, clock),
    )
