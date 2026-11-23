"""Safety group: rules S1 and S2 (D-008, D-022)."""

import datetime as dt

from citebrief.contracts.base import GAS_CO_PATTERNS
from citebrief.contracts.citebook import OPEN_ACTIONS, StaffAction
from citebrief.contracts.citedesk import CLOSED, Inquiry
from citebrief.items import BriefItem
from citebrief.rules import Context, Hit

GAS_CO_LINE = "Gas or CO report: confirm that the customer was told to call 911."


def _patterns(item: BriefItem) -> set[str]:
    record = item.record
    if isinstance(record, Inquiry | StaffAction):
        return set(record.safety_patterns)
    return set()


def is_gas_co(item: BriefItem) -> bool:
    """S2: the item gets the fixed 911 line."""
    return bool(_patterns(item) & GAS_CO_PATTERNS)


def s1_safety(item: BriefItem, ctx: Context) -> Hit | None:
    """S1: any source flag makes a safety item; closed records do not count (D-022)."""
    record = item.record
    if isinstance(record, Inquiry):
        flagged = (
            "HEALTH_SAFETY" in record.escalation_reasons
            or record.urgency == "urgent"
            or is_gas_co(item)
        )
        open_record = record.status not in CLOSED
    elif isinstance(record, StaffAction):
        flagged = record.escalation_reason == "EMERGENCY" or is_gas_co(item)
        open_record = record.status in OPEN_ACTIONS
    else:
        return None
    if not (flagged and open_record):
        return None
    deadline = item.received_at + dt.timedelta(minutes=ctx.settings.reply_minutes_emergency)
    return Hit(rule="S1", group="safety", deadline=deadline)
