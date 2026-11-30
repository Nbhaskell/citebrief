"""One test per rule in docs/REQUIREMENTS.md Section 4, with its boundary cases."""

import datetime as dt
import json
from typing import Any

import pytest

from citebrief.clock import TZ, Clock, load_calendar
from citebrief.config import Settings
from citebrief.connectors import citebook_items, citedesk_items, citetally_items
from citebrief.contracts import CitebookFile, CitedeskFile, CitetallyFile
from citebrief.items import BriefItem
from citebrief.rules import Context
from citebrief.rules.deadline import d1_late_emergency, d2_late_reply, d3_expiring
from citebrief.rules.money import m1_duplicate, m2_outlier, m3_due
from citebrief.rules.order import classify, rank
from citebrief.rules.safety import is_gas_co, s1_safety
from citebrief.template import overflow_line

SETTINGS = Settings(link_base_citedesk="d/", link_base_citebook="b/", link_base_citetally="t/")
HEADER = {"snapshot_at": "2026-11-24T14:00:00Z", "synthetic": True}


def ctx(day: str = "2026-11-24") -> Context:  # 24 Nov 2026 is a Tuesday
    return Context(Clock(load_calendar(), dt.date.fromisoformat(day)), SETTINGS)


def at(day: str, time: str) -> str:
    """A local Los Angeles time as an ISO UTC string."""
    local = dt.datetime.fromisoformat(f"{day}T{time}").replace(tzinfo=TZ)
    return local.astimezone(dt.UTC).isoformat()


def inquiry(**over: Any) -> BriefItem:
    q = {
        "id": "1",
        "received_at": at("2026-11-24", "05:00"),
        "status": "needs_review",
        "urgency": "normal",
        "escalation_reasons": [],
        "safety_patterns": [],
        "text": "A question.",
    } | over
    data = CitedeskFile.model_validate_json(
        json.dumps({"source": "citedesk", **HEADER, "inquiries": [q]})
    )
    return citedesk_items(data, SETTINGS)[0]


def booking(**over: Any) -> BriefItem:
    b = {
        "reference": "CB-000001",
        "service_name": "Drain cleaning",
        "area": "Millrace",
        "status": "held",
        "starts_at": None,
        "ends_at": None,
        "hold_expires_at": at("2026-11-24", "12:00"),
        "created_at": at("2026-11-23", "15:00"),
        "updated_at": at("2026-11-23", "15:00"),
    } | over
    data = CitebookFile.model_validate_json(
        json.dumps(
            {"source": "citebook", **HEADER, "bookings": [b], "actions": [], "open_slots": []}
        )
    )
    return citebook_items(data, SETTINGS)[0]


def test_a_citebook_link_opens_the_conversation_or_the_queue() -> None:
    """BRIEF-98: the link base ends with the console's conversation route."""
    assert action(conversation_id="v1").link == "b/v1"
    assert booking(conversation_id="v2").link == "b/v2"
    assert action().link == "b/"  # no conversation: the base alone opens the console queue


def action(**over: Any) -> BriefItem:
    a = {
        "id": "A1",
        "action_type": "handoff",
        "status": "pending_staff",
        "escalation_reason": None,
        "booking_reference": None,
        "created_at": at("2026-11-24", "05:00"),
        "expires_at": None,
        "safety_patterns": [],
        "text": None,
    } | over
    data = CitebookFile.model_validate_json(
        json.dumps(
            {"source": "citebook", **HEADER, "bookings": [], "actions": [a], "open_slots": []}
        )
    )
    return citebook_items(data, SETTINGS)[0]


def entry(**over: Any) -> BriefItem:
    e = {
        "document_id": "7",
        "document_status": "needs_review",
        "entry_type": "invoice",
        "vendor_name": "Millrace Plumbing Supply Co.",
        "invoice_number": "INV-1",
        "entry_date": "2026-11-20",
        "due_date": None,
        "currency": "USD",
        "total_cents": 5000,
        "received_at": at("2026-11-23", "10:00"),
        "failed_checks": [],
    } | over
    data = CitetallyFile.model_validate_json(
        json.dumps({"source": "citetally", **HEADER, "entries": [e]})
    )
    return citetally_items(data, SETTINGS)[0]


# --- S1, S2 ---


@pytest.mark.parametrize(
    "item",
    [
        inquiry(escalation_reasons=["HEALTH_SAFETY"]),
        inquiry(urgency="urgent"),
        inquiry(safety_patterns=["gas_smell"]),
        inquiry(safety_patterns=["carbon_monoxide"]),
        action(escalation_reason="EMERGENCY"),
        action(safety_patterns=["gas_smell"]),
        inquiry(urgency="urgent", status="approved"),  # D-022: a reply does not end the danger
    ],
)
def test_s1_each_trigger_makes_a_safety_item(item: BriefItem) -> None:
    assert s1_safety(item, ctx()) is not None


@pytest.mark.parametrize(
    "item",
    [
        inquiry(urgency="high"),
        inquiry(urgency="urgent", status="resolved"),  # D-022: closed records do not count
        inquiry(escalation_reasons=["HEALTH_SAFETY"], status="archived"),
        action(escalation_reason="EMERGENCY", status="executed"),
        booking(),
        entry(),
    ],
)
def test_s1_other_items_are_not_safety_items(item: BriefItem) -> None:
    assert s1_safety(item, ctx()) is None


def test_s2_gas_and_co_get_the_fixed_line_and_a_burst_pipe_does_not() -> None:
    assert is_gas_co(inquiry(safety_patterns=["gas_smell"]))
    assert is_gas_co(action(safety_patterns=["carbon_monoxide"]))
    assert not is_gas_co(inquiry(safety_patterns=["burst_pipe"]))


# --- M1, M2, M3 ---


def test_m1_unhandled_duplicate_at_any_amount() -> None:
    assert m1_duplicate(entry(failed_checks=["DUPLICATE_SUSPECT"], total_cents=1), ctx())
    handled = entry(failed_checks=["DUPLICATE_SUSPECT"], document_status="approved")
    assert m1_duplicate(handled, ctx()) is None


def test_m2_outlier_boundary_is_25000_cents() -> None:
    assert m2_outlier(entry(failed_checks=["AMOUNT_OUTLIER"], total_cents=25000), ctx())
    assert m2_outlier(entry(failed_checks=["AMOUNT_OUTLIER"], total_cents=24999), ctx()) is None
    assert m2_outlier(entry(total_cents=99999), ctx()) is None  # no failed check
    approved = entry(
        failed_checks=["AMOUNT_OUTLIER"], total_cents=99999, document_status="approved"
    )
    assert m2_outlier(approved, ctx()) is None  # D-023: a handled outlier is not shown again


@pytest.mark.parametrize(
    ("due", "hit"),
    [
        ("2026-11-23", True),  # overdue
        ("2026-11-24", True),
        ("2026-11-25", True),
        ("2026-11-26", False),
        (None, False),
    ],
)
def test_m3_due_on_or_before_tomorrow(due: str | None, hit: bool) -> None:
    assert (m3_due(entry(due_date=due), ctx()) is not None) is hit


@pytest.mark.parametrize(("due", "late"), [("2026-11-23", True), ("2026-11-24", False)])
def test_m3_is_late_only_when_the_due_date_is_before_today(due: str, late: bool) -> None:
    """BRIEF-97: an overdue invoice carries the late fact, so its sentence can say "overdue"."""
    hit = m3_due(entry(due_date=due), ctx())
    assert hit is not None and hit.late is late


def test_m3_skips_a_handled_entry() -> None:
    assert m3_due(entry(due_date="2026-11-24", document_status="exported"), ctx()) is None


# --- D1, D2, D3 ---


def test_d1_late_after_more_than_30_minutes() -> None:
    as_of = ctx().clock.as_of
    on_time = (as_of - dt.timedelta(minutes=30)).isoformat()
    late = (as_of - dt.timedelta(minutes=30, seconds=1)).isoformat()
    assert not d1_late_emergency(inquiry(urgency="urgent", received_at=on_time), ctx())
    assert d1_late_emergency(inquiry(urgency="urgent", received_at=late), ctx())


def test_d1_a_replied_emergency_is_not_late() -> None:
    old = at("2026-11-23", "20:00")
    assert not d1_late_emergency(
        inquiry(urgency="urgent", status="exported", received_at=old), ctx()
    )


def test_d2_skips_the_closed_date_and_sunday() -> None:
    received = at("2026-11-25", "10:00")  # Wednesday; 26 Nov is closed
    item = inquiry(received_at=received)
    assert d2_late_reply(item, ctx("2026-11-27")) is None  # Friday 06:00
    as_of_ten = Clock(load_calendar(), dt.date(2026, 11, 27))
    late_at = as_of_ten.same_time_business_days_later(item.received_at, 1)
    assert late_at == dt.datetime.fromisoformat(at("2026-11-27", "10:00"))  # late at 10:00 exactly
    assert d2_late_reply(item, ctx("2026-11-28")) is not None
    saturday = inquiry(received_at=at("2026-11-28", "09:00"))
    assert ctx().clock.same_time_business_days_later(
        saturday.received_at, 1
    ) == dt.datetime.fromisoformat(at("2026-11-30", "09:00"))


def test_d2_a_replied_or_closed_inquiry_is_never_late() -> None:
    old = at("2026-11-20", "09:00")
    assert d2_late_reply(inquiry(received_at=old, status="approved"), ctx()) is None
    assert d2_late_reply(inquiry(received_at=old, status="resolved"), ctx()) is None
    assert d2_late_reply(inquiry(received_at=old), ctx()) is not None


@pytest.mark.parametrize(
    ("day", "expires", "hit"),
    [
        ("2026-11-24", "17:00", True),  # weekday close
        ("2026-11-24", "17:01", False),
        ("2026-11-28", "12:00", True),  # Saturday close
        ("2026-11-28", "12:01", False),
        ("2026-11-26", "20:00", True),  # closed date: end of today is 23:59:59
    ],
)
def test_d3_expiry_at_or_before_the_end_of_today(day: str, expires: str, hit: bool) -> None:
    item = booking(hold_expires_at=at(day, expires))
    assert (d3_expiring(item, ctx(day)) is not None) is hit


def test_d3_an_expiry_before_the_as_of_time_is_marked_expired() -> None:
    result = d3_expiring(booking(hold_expires_at=at("2026-11-24", "05:00")), ctx())
    assert result is not None and result.expired


def test_d3_only_open_holds_and_actions_count() -> None:
    assert d3_expiring(booking(status="confirmed"), ctx()) is None
    proposed = action(status="proposed", expires_at=at("2026-11-24", "11:00"))
    assert d3_expiring(proposed, ctx()) is not None
    assert d3_expiring(action(status="pending_staff"), ctx()) is None  # no expiry in Citebook


# --- O1 to O4 ---


def test_o1_groups_come_in_order() -> None:
    items = [
        booking(),
        entry(failed_checks=["DUPLICATE_SUSPECT"]),
        inquiry(urgency="urgent"),
    ]
    assert [r.hit.group for r in rank(items, ctx()).act_today] == ["safety", "money", "deadline"]


def test_o2_order_inside_a_group() -> None:
    # A (10:00, $50), B (10:00, $80), C (no deadline, $500), D (10:00, $80, older than B).
    due = {"due_date": "2026-11-24", "failed_checks": ["DUPLICATE_SUSPECT"]}
    a = entry(document_id="A", total_cents=5000, **due)
    b = entry(document_id="B", total_cents=8000, **due)
    c = entry(document_id="C", total_cents=50000, failed_checks=["DUPLICATE_SUSPECT"])
    d = entry(document_id="D", total_cents=8000, received_at=at("2026-11-20", "10:00"), **due)
    assert [r.item.source_id for r in rank([a, b, c, d], ctx()).act_today] == ["D", "B", "A", "C"]


def test_o3_the_same_event_in_two_sources_gives_two_items() -> None:
    items = [inquiry(urgency="urgent"), action(escalation_reason="EMERGENCY")]
    assert len(rank(items, ctx()).act_today) == 2


def test_o4_limit_with_safety_items_exempt() -> None:
    safety = [inquiry(id=str(n), urgency="urgent") for n in range(3)]
    money = [entry(document_id=str(n), failed_checks=["DUPLICATE_SUSPECT"]) for n in range(6)]
    ranking = rank(safety + money, ctx())
    assert len(ranking.act_today) == 8 and ranking.overflow == 1
    assert overflow_line(1) == "1 more item in the source tools"
    assert overflow_line(2) == "2 more items in the source tools"
    assert overflow_line(0) is None


def test_an_item_that_matches_no_rule_is_not_ranked() -> None:
    assert classify(inquiry(), ctx()) is None
    assert classify(entry(due_date="2026-12-24"), ctx()) is None
