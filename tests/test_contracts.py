import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from citebrief.contracts import BusinessCalendar, CitedeskFile, CitetallyFile
from tools.export_schemas import SCHEMA_DIR, SCHEMAS, render
from tools.extract_business import calendar_from_facts

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT.parent / "citedesk" / "universe" / "facts.json"

ENTRY = {
    "document_id": "7",
    "document_status": "needs_review",
    "entry_type": "invoice",
    "vendor_name": "Millrace Plumbing Supply Co.",
    "invoice_number": "INV-1001",
    "entry_date": "2026-11-20",
    "due_date": "2026-11-25",
    "currency": "USD",
    "total_cents": 125000,
    "received_at": "2026-11-23T17:00:00Z",
    "failed_checks": ["AMOUNT_OUTLIER"],
}


def tally(entry: dict[str, object]) -> str:
    return json.dumps(
        {
            "source": "citetally",
            "snapshot_at": "2026-11-24T14:00:00Z",
            "synthetic": True,
            "entries": [entry],
        }
    )


def test_a_valid_citetally_file_loads() -> None:
    loaded = CitetallyFile.model_validate_json(tally(ENTRY))
    assert loaded.entries[0].total_cents == 125000


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("total_cents", 1250.0),  # money is integer cents (REQ-12)
        ("total_cents", "125000"),
        ("document_status", "paid"),  # not a Citetally status
        ("failed_checks", ["NOT_A_CHECK"]),
        ("received_at", "2026-11-23T17:00:00"),  # a time without a zone
    ],
)
def test_a_wrong_value_is_refused(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        CitetallyFile.model_validate_json(tally({**ENTRY, field: value}))


def test_an_unknown_field_is_refused() -> None:
    with pytest.raises(ValidationError):
        CitetallyFile.model_validate_json(tally({**ENTRY, "customer_phone": "555-0100"}))


def test_a_file_must_be_marked_synthetic() -> None:
    data = {"source": "citedesk", "snapshot_at": "2026-11-24T14:00:00Z", "inquiries": []}
    with pytest.raises(ValidationError):
        CitedeskFile.model_validate_json(json.dumps({**data, "synthetic": False}))
    assert CitedeskFile.model_validate_json(json.dumps({**data, "synthetic": True}))


@pytest.mark.parametrize("name", SCHEMAS)
def test_committed_schemas_match_the_models(name: str) -> None:
    committed = (SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
    assert committed == render(SCHEMAS[name]), "run: python -m tools.export_schemas"


def test_the_business_calendar_fixture_is_valid() -> None:
    path = ROOT / "fixtures" / "business" / "kestrel_hollow.json"
    calendar = BusinessCalendar.model_validate_json(path.read_text(encoding="utf-8"))
    assert [d.date.isoformat() for d in calendar.closed_dates] == [
        "2026-11-26",
        "2026-12-25",
        "2027-01-01",
    ]


@pytest.mark.skipif(not FACTS.exists(), reason="the Citedesk repository is not next to this one")
def test_the_business_calendar_matches_its_source() -> None:
    path = ROOT / "fixtures" / "business" / "kestrel_hollow.json"
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    assert calendar_from_facts(facts) == BusinessCalendar.model_validate_json(path.read_text())
