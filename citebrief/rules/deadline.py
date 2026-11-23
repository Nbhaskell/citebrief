"""Deadline group: rules D1, D2, and D3 (D-010, D-021)."""

import datetime as dt

from citebrief.contracts.citebook import OPEN_ACTIONS, Booking, StaffAction
from citebrief.contracts.citedesk import CLOSED, REPLIED, Inquiry
from citebrief.items import BriefItem
from citebrief.rules import Context, Hit


def _awaits_reply(record: Inquiry) -> bool:
    return record.status not in REPLIED | CLOSED


def d1_late_emergency(item: BriefItem, ctx: Context) -> bool:
    """D1: a safety inquiry with no reply more than A6 minutes after it arrived.

    Returns the "late" fact only; the item stays in the safety group.
    """
    record = item.record
    if not isinstance(record, Inquiry) or not _awaits_reply(record):
        return False
    limit = dt.timedelta(minutes=ctx.settings.reply_minutes_emergency)
    return ctx.clock.as_of - item.received_at > limit


def d2_late_reply(item: BriefItem, ctx: Context) -> Hit | None:
    """D2: an inquiry with no reply at the same clock time on the next business day."""
    record = item.record
    if not isinstance(record, Inquiry) or not _awaits_reply(record):
        return None
    late_at = ctx.clock.same_time_business_days_later(
        item.received_at, ctx.settings.reply_business_days
    )
    if ctx.clock.as_of < late_at:
        return None
    return Hit(rule="D2", group="deadline", deadline=late_at, late=True)


def expiry(item: BriefItem) -> dt.datetime | None:
    """The expiry of an open hold or an open action, else None."""
    record = item.record
    if isinstance(record, Booking) and record.status == "held":
        return record.hold_expires_at
    if isinstance(record, StaffAction) and record.status in OPEN_ACTIONS:
        return record.expires_at
    return None


def d3_expiring(item: BriefItem, ctx: Context) -> Hit | None:
    """D3: a hold or action that expires at or before the end of today, expired ones included."""
    expires = expiry(item)
    if expires is None or expires > ctx.clock.end_of_today:
        return None
    return Hit(rule="D3", group="deadline", deadline=expires, expired=expires < ctx.clock.as_of)
