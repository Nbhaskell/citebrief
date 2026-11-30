"""Money group: rules M1, M2, and M3 (D-009, D-021)."""

import datetime as dt

from citebrief.contracts.citetally import HANDLED, Entry
from citebrief.items import BriefItem
from citebrief.rules import Context, Hit


def _due_deadline(entry: Entry, ctx: Context) -> dt.datetime | None:
    return ctx.clock.day_close_or_end(entry.due_date) if entry.due_date else None


def m1_duplicate(item: BriefItem, ctx: Context) -> Hit | None:
    """M1: an unhandled entry with a failed DUPLICATE_SUSPECT check, at any amount."""
    e = item.record
    if not isinstance(e, Entry) or e.document_status in HANDLED:
        return None
    if "DUPLICATE_SUSPECT" not in e.failed_checks:
        return None
    return Hit(rule="M1", group="money", deadline=_due_deadline(e, ctx))


def m2_outlier(item: BriefItem, ctx: Context) -> Hit | None:
    """M2: an unhandled entry with a failed AMOUNT_OUTLIER check, total at or above A7 (D-023)."""
    e = item.record
    if not isinstance(e, Entry) or e.document_status in HANDLED:
        return None
    if "AMOUNT_OUTLIER" not in e.failed_checks:
        return None
    if e.total_cents < ctx.settings.outlier_cents:
        return None
    return Hit(rule="M2", group="money", deadline=_due_deadline(e, ctx))


def m3_due(item: BriefItem, ctx: Context) -> Hit | None:
    """M3: an unhandled entry due on or before tomorrow, overdue ones included."""
    e = item.record
    if not isinstance(e, Entry) or e.document_status in HANDLED or e.due_date is None:
        return None
    tomorrow = ctx.clock.brief_date + dt.timedelta(days=1)
    if e.due_date > tomorrow:
        return None
    late = e.due_date < ctx.clock.brief_date  # overdue (BRIEF-97); no rule ranks by it
    return Hit(rule="M3", group="money", deadline=_due_deadline(e, ctx), late=late)
