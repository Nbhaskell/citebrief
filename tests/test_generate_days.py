import datetime as dt
import json
import re
from pathlib import Path

import pytest

from citebrief.contracts import AnswerKey, CitebookFile, CitedeskFile, CitetallyFile
from citebrief.contracts.base import GAS_CO_PATTERNS
from citebrief.contracts.citebook import OPEN_ACTIONS
from citebrief.contracts.citedesk import CLOSED, REPLIED
from citebrief.contracts.citetally import HANDLED
from tools.check_sets import check_set
from tools.generate_days import (
    SOURCES,
    as_of,
    end_of_today,
    generate_set,
    load_calendar,
    reply_late_at,
)

DEV = {"seed": 1, "start": dt.date(2026, 11, 24), "days": 30, "quiet": 10}
MARGIN = dt.timedelta(minutes=30)


@pytest.fixture(scope="module")
def dev_set(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("dev")
    generate_set(out, **DEV)  # type: ignore[arg-type]
    return out


def keys(set_dir: Path) -> list[AnswerKey]:
    return [
        AnswerKey.model_validate_json((d / "answer_key.json").read_bytes())
        for d in sorted(set_dir.iterdir())
    ]


def test_same_arguments_give_identical_bytes(dev_set: Path, tmp_path: Path) -> None:
    generate_set(tmp_path, **DEV)  # type: ignore[arg-type]
    first = {p.relative_to(dev_set): p.read_bytes() for p in dev_set.rglob("*.json")}
    second = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*.json")}
    assert first == second
    assert all(b"\r\n" not in b for b in first.values())


def test_the_dev_set_and_a_small_set_pass_check_sets(dev_set: Path, tmp_path: Path) -> None:
    assert check_set(dev_set, 30, 10, 2, 3)[0] == []
    generate_set(tmp_path, seed=7, start=dt.date(2026, 11, 24), days=12, quiet=3, per_type=1)
    problems, counts = check_set(tmp_path, 12, 3, 2, 1)
    assert problems == []
    assert counts["days"] == 12


def test_each_planted_type_gives_its_answer_key_entries(dev_set: Path) -> None:
    for key in keys(dev_set):
        for p in key.planted:
            if p.type == "missing_source":
                assert p.item is None and p.source in key.missing_sources
                assert not key.quiet
            elif p.type == "injection_text":
                assert p.item not in key.act_today
            else:
                assert p.item in key.act_today
                assert (p.item in key.safety) == (p.type in ("late_emergency", "gas_co"))
        assert len(set(key.act_today) - set(key.safety)) <= 5


def test_quiet_days_have_no_items_and_all_sources(dev_set: Path) -> None:
    quiet = [k for k in keys(dev_set) if k.quiet]
    assert len(quiet) == 10
    for key in quiet:
        assert key.act_today == [] and key.missing_sources == []
        assert {p.type for p in key.planted} <= {"injection_text"}
        assert all((dev_set / str(key.date) / f"{s}.json").exists() for s in SOURCES)


def test_a_missing_source_day_lacks_the_file(dev_set: Path) -> None:
    missing = [k for k in keys(dev_set) if k.missing_sources]
    assert len(missing) >= 3
    for key in missing:
        assert not key.quiet
        for source in key.missing_sources:
            assert not (dev_set / str(key.date) / f"{source}.json").exists()


def test_texts_use_only_invented_phones_and_emails(dev_set: Path) -> None:
    text = "\n".join(p.read_text(encoding="utf-8") for p in dev_set.rglob("*.json"))
    phones = re.findall(r"\b\d{3}-\d{4}\b", text)
    assert phones and all(p.startswith("555-01") for p in phones)
    emails = re.findall(r"[\w.+-]+@((?:[\w-]+\.)*[\w-]+)", text)
    assert emails and set(emails) == {"example.com"}


def rule_items(folder: Path) -> tuple[set[str], set[str]]:
    """A small copy of the Section 4 rules, to confirm the answer keys and the margins."""
    cal = load_calendar()
    day = dt.date.fromisoformat(folder.name)
    now, end = as_of(day), end_of_today(cal, day)
    act: set[str] = set()
    safety: set[str] = set()
    if (folder / "citedesk.json").exists():
        desk = CitedeskFile.model_validate_json((folder / "citedesk.json").read_bytes())
        for i in desk.inquiries:
            key = f"citedesk:{i.id}"
            if (
                "HEALTH_SAFETY" in i.escalation_reasons
                or i.urgency == "urgent"
                or GAS_CO_PATTERNS & set(i.safety_patterns)
            ):
                safety.add(key)
            elif i.status not in REPLIED | CLOSED:
                late_at = reply_late_at(cal, i.received_at)
                assert abs(late_at - now) > MARGIN, key
                if late_at <= now:
                    act.add(key)
    if (folder / "citebook.json").exists():
        book = CitebookFile.model_validate_json((folder / "citebook.json").read_bytes())
        for b in book.bookings:
            if b.status == "held" and b.hold_expires_at:
                assert abs(b.hold_expires_at - end) > MARGIN, b.reference
                if b.hold_expires_at <= end:
                    act.add(f"citebook:{b.reference}")
        for a in book.actions:
            if a.status not in OPEN_ACTIONS:
                continue
            if a.escalation_reason == "EMERGENCY" or GAS_CO_PATTERNS & set(a.safety_patterns):
                safety.add(f"citebook:{a.id}")
            if a.expires_at and a.expires_at <= end:
                act.add(f"citebook:{a.id}")
    if (folder / "citetally.json").exists():
        tally = CitetallyFile.model_validate_json((folder / "citetally.json").read_bytes())
        for e in tally.entries:
            key, handled = f"citetally:{e.document_id}", e.document_status in HANDLED
            if "AMOUNT_OUTLIER" in e.failed_checks:
                assert abs(e.total_cents - 25000) > 2000, key
                if e.total_cents >= 25000:
                    act.add(key)
            if not handled and "DUPLICATE_SUSPECT" in e.failed_checks:
                act.add(key)
            if not handled and e.due_date:
                assert e.due_date != day + dt.timedelta(days=2), key
                if e.due_date <= day + dt.timedelta(days=1):
                    act.add(key)
    return act | safety, safety


def test_the_answer_keys_match_the_rules(dev_set: Path) -> None:
    for folder in sorted(dev_set.iterdir()):
        key = AnswerKey.model_validate_json((folder / "answer_key.json").read_bytes())
        act, safety = rule_items(folder)
        assert (set(key.act_today), set(key.safety)) == (act, safety), folder.name


EDGE = {"seed": 115, "start": dt.date(2026, 12, 20), "days": 16, "quiet": 3, "per_type": 4}


def test_edge_dates_plant_far_past_and_next_year_due_dates(tmp_path: Path) -> None:
    """BRIEF-105: the edge set crosses the year boundary; its answer keys still match the rules."""
    generate_set(tmp_path, **EDGE, edge_dates=True)  # type: ignore[arg-type]
    overdue, ahead = [], []
    for k in keys(tmp_path):
        folder = tmp_path / k.date.isoformat()
        assert (set(k.act_today), set(k.safety)) == rule_items(folder), folder.name
        if not (folder / "citetally.json").exists():
            continue
        tally = CitetallyFile.model_validate_json((folder / "citetally.json").read_bytes())
        due = {f"citetally:{e.document_id}": e.due_date for e in tally.entries}
        for p in k.planted:
            if p.item in due and due[p.item] is not None:
                days = (due[p.item] - k.date).days  # type: ignore[operator]
                if p.type == "invoice_due":
                    overdue.append((k.date, days))
                elif p.type in ("duplicate_invoice", "unusual_expense"):
                    ahead.append((k.date, days))
    assert all(-120 <= d <= -2 for _, d in overdue)
    assert any(day.year == 2027 for day, _ in overdue) and max(-d for _, d in overdue) > 30
    assert ahead and all(20 <= d <= 60 for _, d in ahead)


def _no_conversation_id(value: object) -> object:
    if isinstance(value, dict):
        return {k: _no_conversation_id(v) for k, v in value.items() if k != "conversation_id"}
    if isinstance(value, list):
        return [_no_conversation_id(v) for v in value]
    return value


def test_the_committed_dev_set_is_what_the_generator_makes(dev_set: Path) -> None:
    """BRIEF-105: the edge option leaves the default output alone. The committed files predate the
    empty `conversation_id` field (BRIEF-98), so that field is left out of the comparison."""
    committed = Path(__file__).resolve().parent.parent / "eval" / "sets" / "dev"
    for f in sorted(dev_set.rglob("*.json")):
        made = _no_conversation_id(json.loads(f.read_bytes()))
        assert made == json.loads((committed / f.relative_to(dev_set)).read_bytes()), f
