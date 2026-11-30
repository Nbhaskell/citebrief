"""Every fixed text of the brief, each in one place (TRD Section 4.7). Each text has a test.

`item_sentence` is the no-model sentence for an "Act today" item (the E4 baseline). It replaces a
model sentence that fails its checks twice (D-013), so it uses only values that pass the checks.
"""

from collections.abc import Sequence

from citebrief.compute import SinceYesterday
from citebrief.contracts.citebook import Booking, StaffAction
from citebrief.items import BriefItem
from citebrief.rules import Hit
from citebrief.writer import format_money

GAS_CO_LINE = "Gas or CO report: confirm that the customer was told to call 911."  # S2
NOTHING_NEEDS_ACTION = "Nothing needs action today"  # REQ-16
CLOSED_TODAY = "Closed today"  # REQ-10
WARNING_BANNER = (  # REQ-15
    "Some sentences failed the checks and show fixed text. Check those items in the source tools."
)
SOURCE_NAMES = {"citedesk": "Citedesk", "citebook": "Citebook", "citetally": "Citetally"}


def overflow_line(count: int) -> str | None:  # REQ-09
    if count == 0:
        return None
    return (
        "1 more item in the source tools"
        if count == 1
        else f"{count} more items in the source tools"
    )


def more_jobs_line(count: int) -> str | None:  # REQ-10
    return f"{count} more jobs in Citebook" if count else None


def instruction_text_line(key: str) -> str:  # REQ-11
    return f"Possible instruction text in {key}; check it in the source tool before replying."


def missing_sources_line(missing: Sequence[str]) -> str:  # REQ-16, with "Act today" empty
    names = " and ".join(SOURCE_NAMES[s] for s in sorted(missing))
    return f"Nothing urgent in the sources that loaded. {names} data is missing."


def empty_act_today(missing: Sequence[str]) -> str:
    """The "Act today" text when it has no items (REQ-16). The model is not called."""
    return missing_sources_line(missing) if missing else NOTHING_NEEDS_ACTION


def item_sentence(item: BriefItem, hit: Hit) -> str:
    """The no-model sentence for one item. It names the item ID and no other value (D-026)."""
    record, ident = item.record, item.source_id
    if hit.rule == "S1":
        return f"Safety report {ident}: check it in {SOURCE_NAMES[item.source]} now."
    if hit.rule == "M1":
        return f"Invoice {ident} may be a duplicate: check it before it is paid."
    if hit.rule == "M2":
        return f"Invoice {ident} is much higher than usual: check it before it is approved."
    if hit.rule == "M3":
        if hit.late:
            return f"Invoice {ident} is overdue: check it in Citetally."
        return f"Invoice {ident} is due soon: check its due date in Citetally."
    if hit.rule == "D2":
        return f"Inquiry {ident} has had no reply: reply in Citedesk."
    when = "has expired" if hit.expired else "expires today"
    if isinstance(record, Booking):
        return f"Hold {record.reference} {when}: confirm or release it in Citebook."
    if isinstance(record, StaffAction):
        return f"Staff action {ident} {when}: check it in Citebook."
    return f"Item {ident}: check it in {SOURCE_NAMES[item.source]}."


def _count(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def since_lines(since: SinceYesterday, missing: Sequence[str] = ()) -> list[str]:
    """The "Since yesterday" lines (REQ-11): counts and totals from code, then fixed lines.

    A missing source has no counts, so it gets one line that says so, never a count of 0.
    """
    lines = []
    if "citedesk" in missing:
        lines.append("Inquiries: Citedesk data is missing.")
    else:
        lines.append(_count(since.new_inquiries, "new inquiry", "new inquiries"))
    if "citebook" in missing:
        lines.append("Bookings: Citebook data is missing.")
    else:
        lines += [
            _count(since.new_bookings, "new booking", "new bookings"),
            _count(since.cancellations, "cancellation", "cancellations"),
            _count(since.expired_holds, "expired hold", "expired holds"),
        ]
    if "citetally" in missing:
        lines.append("Invoices: Citetally data is missing.")
    else:
        lines.append(
            _count(since.invoices_received, "invoice received", "invoices received")
            + f", total {format_money(since.invoices_total_cents)}"
        )
    return lines + [instruction_text_line(key) for key in since.instruction_text]


def source_line(name: str, state: str, error_code: str | None) -> str | None:  # REQ-05
    if state == "missing":
        return f"{SOURCE_NAMES[name]} data is missing."
    if state == "broken":
        return f"{SOURCE_NAMES[name]} data could not be read ({error_code})."
    return None
