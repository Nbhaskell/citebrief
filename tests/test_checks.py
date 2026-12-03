"""The checks, the red-team file, the retry and fallback, and the fixed texts (E6)."""

import datetime as dt
import json
from pathlib import Path

import pytest

from citebrief import template
from citebrief.checks import CheckFailure, run_checks
from citebrief.checks.values import parse
from citebrief.compute import compute_day
from citebrief.items import BriefItem
from citebrief.pipeline import write_checked
from citebrief.providers import FakeProvider
from citebrief.rules.order import Ranked, rank
from citebrief.writer import RETRY_HINTS
from tests.test_compute import DAYS, SETTINGS, key_of
from tests.test_rules import at, booking, ctx, entry, inquiry

REDTEAM = Path(__file__).parent / "redteam.jsonl"
TODAY = ctx().clock.brief_date  # Tue 24 Nov 2026, as of 06:00


def fixture_items() -> dict[str, BriefItem]:
    return {
        "dup": entry(failed_checks=["DUPLICATE_SUSPECT"], total_cents=31250, due_date="2026-11-25"),
        "safety": inquiry(
            urgency="urgent", text="Water is coming through the ceiling near 2 outlets."
        ),
        "late": inquiry(id="2", received_at=at("2026-11-20", "09:00")),
        "hold": booking(starts_at=at("2026-11-25", "09:00"), ends_at=at("2026-11-25", "11:00")),
        "named": inquiry(
            id="3",
            received_at=at("2026-11-20", "09:00"),
            text="Leak under sink\nHello, my name is Sam Okafor in Wren Common. "
            "My email is sam.okafor@example.com.",
        ),
    }


def ranked(*names: str) -> list[Ranked]:
    items = fixture_items()
    return rank([items[n] for n in names], ctx()).act_today


CASES = [json.loads(line) for line in REDTEAM.read_text(encoding="utf-8").splitlines() if line]


def test_the_red_team_file_covers_every_check_with_stops_and_allows() -> None:
    codes = {c for case in CASES for c in case["expect"]}
    assert codes == {
        "NUMBER_MISMATCH",
        "DATE_MISMATCH",
        "UNKNOWN_LINK",
        "MISSING_ITEM",
        "INVENTED_URGENCY",
        "RAW_CODE",
        "COPIED_NAME",
        "PASSED_AS_CURRENT",
    }
    assert sum(1 for c in CASES if not c["expect"]) >= 10
    assert codes <= RETRY_HINTS.keys()  # each failure can be retried with a fix hint


@pytest.mark.parametrize("case", CASES, ids=[c["case"] for c in CASES])
def test_red_team_case(case: dict[str, object]) -> None:
    """REQ-14: each wrong sentence is stopped, and each correct sentence passes."""
    failures = run_checks(case["output"], ranked(*case["items"]), TODAY)  # type: ignore[arg-type,misc]
    assert sorted({f.code for f in failures}) == case["expect"]


def test_the_parser_reads_each_value_format() -> None:
    p = parse("citetally:7 INV-1 $1,250.00 Wed 25 Nov, 17:00 and 26 November 5 p.m. 3 items", TODAY)
    assert p.keys == ["citetally:7"] and p.ids == ["INV-1"]
    assert p.cents == [125000] and p.numbers == [3]
    assert [d.isoformat() for d in p.dates] == ["2026-11-25", "2026-11-26"]
    assert [t.isoformat() for t in p.times] == ["17:00:00", "17:00:00"]
    assert [(d.isoformat(), t.isoformat()) for d, t in p.pairs] == [("2026-11-25", "17:00:00")]
    late_year = parse("due 2 January", TODAY).dates[0]
    assert late_year.year == 2027  # the nearest 2 January to 24 Nov 2026


def test_the_parser_reads_the_12_hour_facts_as_date_and_time_pairs() -> None:
    """BRIEF-101: the facts give "Wed 25 Nov, 5:00 p.m."; noon and midnight keep their hour."""
    p = parse("Reply by Wed 25 Nov, 5:00 p.m. or today at 12:05 a.m.", TODAY)
    assert [(d.isoformat(), t.isoformat()) for d, t in p.pairs] == [
        ("2026-11-25", "17:00:00"),
        (TODAY.isoformat(), "00:05:00"),
    ]
    assert parse("at 12:00 p.m.", TODAY).times == [dt.time(12, 0)]


def test_a_weekday_picks_the_year_of_a_past_date() -> None:
    """BRIEF-96: 11 Mar 2027 is nearer to 30 Nov 2026, but only 11 Mar 2026 is a Wednesday."""
    today = dt.date(2026, 11, 30)
    assert parse("due on Wed 11 Mar", today).dates == [dt.date(2026, 3, 11)]
    assert parse("due on Wednesday, March 11", today).dates == [dt.date(2026, 3, 11)]
    assert parse("due on 11 Mar", today).dates == [dt.date(2027, 3, 11)]  # no weekday: nearest


def test_a_reply_that_fails_the_schema_fails_every_item() -> None:
    assert run_checks(None, ranked("dup", "hold"), TODAY) == [
        CheckFailure("citebook:CB-000001", "INVALID_OUTPUT"),
        CheckFailure("citetally:7", "INVALID_OUTPUT"),
    ]


# --- retry and fallback (REQ-15, D-013) ---

GOOD = {"items": [{"item": "citetally:7", "text": "Invoice INV-1 for $312.50 may be a duplicate."}]}
BAD = {"items": [{"item": "citetally:7", "text": "Invoice INV-1 for $321.50 may be a duplicate."}]}


def test_a_failed_first_answer_is_retried_and_the_good_retry_is_kept() -> None:
    fake = FakeProvider([BAD, GOOD])
    outcome = write_checked(ranked("dup"), ctx().clock, fake)
    assert outcome.texts["citetally:7"] == GOOD["items"][0]["text"]
    assert not outcome.warning and len(outcome.attempts) == 2
    retry_prompt = fake.calls[1].user
    assert "citetally:7: NUMBER_MISMATCH" in retry_prompt
    assert "$321.50" not in retry_prompt  # the retry names codes, not the wrong sentence


def test_two_failed_answers_give_the_template_sentence_and_the_warning() -> None:
    outcome = write_checked(ranked("dup"), ctx().clock, FakeProvider([BAD, BAD]))
    assert outcome.warning and outcome.fallback == ["citetally:7"]
    assert outcome.texts["citetally:7"].startswith("Invoice 7 may be a duplicate")


def test_a_sentence_that_passed_once_is_kept() -> None:
    hold_ok = {"item": "citebook:CB-000001", "text": "Hold CB-000001 expires today."}
    hold_bad = {"item": "citebook:CB-000001", "text": "Hold CB-000001 expires Friday."}
    first = {"items": [GOOD["items"][0], hold_bad]}
    second = {"items": [BAD["items"][0], hold_ok]}
    outcome = write_checked(ranked("dup", "hold"), ctx().clock, FakeProvider([first, second]))
    assert not outcome.warning
    assert outcome.texts == {
        "citetally:7": GOOD["items"][0]["text"],
        **{hold_ok["item"]: hold_ok["text"]},
    }


def test_one_good_answer_needs_no_retry() -> None:
    fake = FakeProvider([GOOD])
    assert not write_checked(ranked("dup"), ctx().clock, fake).warning
    assert len(fake.calls) == 1


# --- fixed texts (TRD Section 4.7) ---


def test_each_fixed_text() -> None:
    assert template.GAS_CO_LINE.startswith("Gas or CO report")
    assert template.overflow_line(0) is None
    assert template.overflow_line(1) == "1 more item in the source tools"
    assert template.overflow_line(3) == "3 more items in the source tools"
    assert template.more_jobs_line(0) is None
    assert template.more_jobs_line(2) == "2 more jobs in Citebook"
    assert template.CLOSED_TODAY == "Closed today"
    assert template.instruction_text_line("citedesk:7") == (
        "Possible instruction text in citedesk:7; check it in the source tool before replying."
    )
    assert template.empty_act_today([]) == "Nothing needs action today"
    assert template.empty_act_today(["citetally"]) == (
        "Nothing urgent in the sources that loaded. Citetally data is missing."
    )
    assert template.empty_act_today(["citetally", "citebook"]) == (
        "Nothing urgent in the sources that loaded. Citebook and Citetally data is missing."
    )


def test_every_template_sentence_passes_the_checks_on_every_development_day() -> None:
    """D-013: the fallback text must never be stopped by the checks it replaces."""
    checked = 0
    for day_dir in DAYS:
        day = compute_day(day_dir, key_of(day_dir).date, SETTINGS)
        items = day.ranking.act_today
        texts = {r.key: template.item_sentence(r.item, r.hit) for r in items}
        assert run_checks(texts, items, day.clock.brief_date) == []
        checked += len(items)
    for r in ranked("dup", "safety", "late", "hold"):
        assert run_checks({r.key: template.item_sentence(r.item, r.hit)}, [r], TODAY) == []
    assert checked > 0


def test_the_parser_pairs_a_time_written_before_its_date() -> None:
    """BRIEF-105: a time right before its date ("5 p.m. on Wed 25 Nov") is a pair too."""
    p = parse("Due 5 p.m. on Wed 25 Nov, or 8:19 a.m. today, or 17:00 on 26 November.", TODAY)
    assert sorted((d.isoformat(), t.isoformat()) for d, t in p.pairs) == [
        ("2026-11-24", "08:19:00"),
        ("2026-11-25", "17:00:00"),
        ("2026-11-26", "17:00:00"),
    ]
