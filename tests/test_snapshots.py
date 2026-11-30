import csv
import datetime as dt
import io
import sqlite3
from decimal import Decimal

import pytest

from citebrief.contracts import CitebookFile, CitedeskFile, CitetallyFile
from citebrief.contracts.base import SourceFile
from tools.snapshot_sources import (
    CSV_NAME,
    OUT,
    build,
    citebook_records,
    citedesk_inquiries,
    citetally_csv,
    citetally_entries,
    validate,
)

AT = dt.datetime(2026, 11, 24, 14, 0, tzinfo=dt.UTC)


def signed_cents(snapshot: CitetallyFile) -> dict[str, int]:
    return {
        e.document_id: -e.total_cents if e.entry_type == "credit_note" else e.total_cents
        for e in snapshot.entries
    }


def csv_cents(text: str) -> dict[str, int]:
    return {
        row["document_id"]: int(Decimal(row["total"]) * 100)
        for row in csv.DictReader(io.StringIO(text))
    }


# ---- committed snapshots -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "model"),
    [
        ("citedesk.json", CitedeskFile),
        ("citebook.json", CitebookFile),
        ("citetally.json", CitetallyFile),
    ],
)
def test_each_committed_snapshot_validates(name: str, model: type[SourceFile]) -> None:
    raw = (OUT / name).read_bytes()
    assert b"\r\n" not in raw
    loaded = model.model_validate_json(raw)
    assert loaded.synthetic is True


def test_the_citedesk_snapshot_has_every_inquiry() -> None:
    loaded = CitedeskFile.model_validate_json((OUT / "citedesk.json").read_bytes())
    assert len(loaded.inquiries) == 24  # REQ-01: citedesk/data/trial.db


def test_the_citetally_snapshot_totals_match_its_csv() -> None:
    loaded = CitetallyFile.model_validate_json((OUT / "citetally.json").read_bytes())
    assert signed_cents(loaded) == csv_cents((OUT / CSV_NAME).read_text(encoding="utf-8"))


# ---- mapping, on a tiny database built here ----------------------------------------------------


def database(script: str) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(script)
    return conn


CITEDESK = """
CREATE TABLE inquiries (id INTEGER PRIMARY KEY, received_at TEXT, status TEXT, urgency TEXT,
  subject TEXT, body TEXT);
CREATE TABLE escalations (id INTEGER PRIMARY KEY, inquiry_id INTEGER, reason_code TEXT,
  resolved INTEGER);
INSERT INTO inquiries VALUES (1, '2026-11-23T15:00:00Z', 'escalated', 'urgent', 'Help',
  'I smell gas'), (2, '2026-11-23T16:00:00Z', 'received', NULL, NULL, 'Quote please');
INSERT INTO escalations VALUES (1, 1, 'HEALTH_SAFETY', 0), (2, 1, 'COMPLAINT', 1),
  (3, 1, 'HEALTH_SAFETY', 0), (4, 1, 'MANUAL', 0);
"""


def test_citedesk_rows_map_to_inquiries() -> None:
    def hits(text: str) -> list[str]:
        return ["gas_smell"] if "gas" in text else []

    inquiries = citedesk_inquiries(database(CITEDESK), hits)
    assert inquiries[0]["text"] == "Help\n\nI smell gas"
    assert inquiries[0]["escalation_reasons"] == ["HEALTH_SAFETY", "MANUAL"]  # unresolved, once
    assert inquiries[0]["safety_patterns"] == ["gas_smell"]
    assert inquiries[1]["text"] == "Quote please"
    assert inquiries[1]["urgency"] is None
    assert inquiries[1]["escalation_reasons"] == []
    validate(CitedeskFile, "citedesk", {"inquiries": inquiries}, AT)


CITEBOOK = """
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE services (code TEXT PRIMARY KEY, name TEXT);
CREATE TABLE customers (id TEXT PRIMARY KEY, zip_code TEXT);
CREATE TABLE slots (id TEXT PRIMARY KEY, starts_at TEXT, ends_at TEXT, status TEXT);
CREATE TABLE bookings (id TEXT PRIMARY KEY, reference TEXT, customer_id TEXT, service_code TEXT,
  slot_id TEXT, status TEXT, hold_expires_at TEXT, created_at TEXT, updated_at TEXT);
CREATE TABLE messages (id TEXT PRIMARY KEY, conversation_id TEXT, seq INTEGER);
CREATE TABLE screen_flags (id TEXT PRIMARY KEY, message_id TEXT, flag TEXT, detail TEXT);
CREATE TABLE actions (id TEXT PRIMARY KEY, conversation_id TEXT, action_type TEXT, status TEXT,
  booking_id TEXT, summary TEXT, escalation_reason TEXT, expires_at TEXT, created_at TEXT);
INSERT INTO settings VALUES ('zip_areas', '{"00011": {"area": "Millrace", "zone": "core"}}');
INSERT INTO services VALUES ('DRAIN', 'Drain cleaning');
INSERT INTO customers VALUES ('c1', '00011'), ('c2', '99999');
INSERT INTO slots VALUES ('s1', '2026-11-24T16:00:00Z', '2026-11-24T18:00:00Z', 'held'),
  ('s2', '2026-11-24T18:00:00Z', '2026-11-24T20:00:00Z', 'open');
INSERT INTO bookings VALUES
  ('b1', 'CB-AAAAAA', 'c1', 'DRAIN', 's1', 'held', '2026-11-23T20:00:00Z',
   '2026-11-23T16:00:00Z', '2026-11-23T16:00:00Z'),
  ('b2', 'CB-BBBBBB', 'c2', 'DRAIN', 'gone', 'cancelled', NULL,
   '2026-11-23T17:00:00Z', '2026-11-23T17:00:00Z');
INSERT INTO messages VALUES ('m1', 'v1', 1), ('m2', 'v1', 2), ('m3', 'v2', 1);
INSERT INTO screen_flags VALUES ('f1', 'm1', 'EMERGENCY', '["gas_smell"]'),
  ('f2', 'm2', 'EMERGENCY', '["gas_smell", "flooding"]'),
  ('f3', 'm3', 'SUSPICIOUS_INPUT', '["ignore_instructions"]');
INSERT INTO actions VALUES
  ('a1', 'v1', 'handoff', 'pending_staff', NULL, 'Conversation handed to the team',
   'EMERGENCY', NULL, '2026-11-23T16:05:00Z'),
  ('a2', 'v2', 'hold_create', 'proposed', 'b1', 'Drain cleaning hold', NULL,
   '2026-11-23T16:35:00Z', '2026-11-23T16:06:00Z');
"""


def test_citebook_rows_map_to_bookings_actions_and_slots() -> None:
    records = citebook_records(database(CITEBOOK))
    held, cancelled = records["bookings"]
    assert held["area"] == "Millrace"
    assert held["starts_at"] == "2026-11-24T16:00:00Z"
    assert cancelled["area"] is None  # ZIP code outside the service area
    assert cancelled["starts_at"] is None  # slot released
    handoff, hold = records["actions"]
    assert handoff["safety_patterns"] == ["gas_smell", "flooding"]  # EMERGENCY flags only
    assert handoff["booking_reference"] is None
    assert hold["safety_patterns"] == []
    assert hold["booking_reference"] == "CB-AAAAAA"
    assert (handoff["conversation_id"], hold["conversation_id"]) == ("v1", "v2")  # BRIEF-98
    assert held["conversation_id"] == "v2"  # from its hold action
    assert cancelled["conversation_id"] is None  # no action names it
    assert records["open_slots"] == [
        {"starts_at": "2026-11-24T18:00:00Z", "ends_at": "2026-11-24T20:00:00Z"}
    ]
    validate(CitebookFile, "citebook", records, AT)


CITETALLY = """
CREATE TABLE documents (id INTEGER PRIMARY KEY, status TEXT, created_at TEXT);
CREATE TABLE vendors (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE categories (id INTEGER PRIMARY KEY, code TEXT);
CREATE TABLE entries (id INTEGER PRIMARY KEY, document_id INTEGER, entry_type TEXT,
  vendor_id INTEGER, vendor_name_raw TEXT, invoice_number TEXT, entry_date TEXT, due_date TEXT,
  po_number TEXT, currency TEXT, subtotal_minor INTEGER, tax_total_minor INTEGER,
  shipping_minor INTEGER, discount_minor INTEGER, total_minor INTEGER, category_id INTEGER);
CREATE TABLE checks (id INTEGER PRIMARY KEY, document_id INTEGER, check_code TEXT,
  passed INTEGER, overridden INTEGER);
INSERT INTO documents VALUES (7, 'needs_review', '2026-11-23T17:00:00Z'),
  (8, 'approved', '2026-11-23T18:00:00Z');
INSERT INTO vendors VALUES (1, 'Millrace Plumbing Supply Co.');
INSERT INTO categories VALUES (1, 'MATERIALS');
INSERT INTO entries VALUES
  (1, 7, 'invoice', 1, 'Millrace Plumbing', 'INV-1001', '2026-11-20', '2026-11-25', NULL, 'USD',
   115000, 10000, NULL, 0, 125000, 1),
  (2, 8, 'credit_note', NULL, '=Saltmarsh Supply', 'CN-7', '2026-11-21', NULL, NULL, 'USD',
   NULL, NULL, NULL, NULL, 3595, NULL);
INSERT INTO checks VALUES (1, 7, 'AMOUNT_OUTLIER', 0, 0), (2, 7, 'DATE_SANITY', 0, 1),
  (3, 7, 'UNKNOWN_VENDOR', 1, 0), (4, 8, 'UNKNOWN_VENDOR', 0, 0);
"""


def test_citetally_rows_map_to_entries() -> None:
    invoice, credit = citetally_entries(database(CITETALLY))
    assert invoice["vendor_name"] == "Millrace Plumbing Supply Co."  # matched vendor wins
    assert invoice["failed_checks"] == ["AMOUNT_OUTLIER"]  # not passed and not overridden
    assert invoice["received_at"] == "2026-11-23T17:00:00Z"
    assert credit["vendor_name"] == "=Saltmarsh Supply"  # as printed when no vendor matched
    assert credit["total_cents"] == 3595  # stored positive


def test_the_citetally_csv_negates_credit_notes_and_neutralises_formulas() -> None:
    rows = list(csv.DictReader(io.StringIO(citetally_csv(database(CITETALLY)))))
    assert rows[0]["subtotal"] == "1150.00"
    assert rows[0]["discount"] == "0.00"
    assert rows[0]["shipping"] == ""
    assert rows[0]["category"] == "MATERIALS"
    assert rows[1]["total"] == "-35.95"
    assert rows[1]["vendor"] == "'=Saltmarsh Supply"


def test_built_citetally_totals_match_its_csv() -> None:
    files = build("citetally", database(CITETALLY), AT)
    loaded = CitetallyFile.model_validate_json(files["citetally.json"])
    assert signed_cents(loaded) == csv_cents(files[CSV_NAME]) == {"7": 125000, "8": -3595}
