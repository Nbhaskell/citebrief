"""Write read-only snapshots of the sister databases into fixtures/snapshots/ (BRIEF-23).

  python -m tools.snapshot_sources [--citedesk PATH] [--citebook PATH] [--citetally PATH]

Each database is opened with mode=ro, and nothing is written to the sister repositories. Each file
is validated against its contract before it is written; a source that fails is not written, and
the command exits with status 1. Citetally also gets citetally_entries.csv, in the column layout
of its entries_csv export profile (REQ-03 cross-check).
"""

import argparse
import csv
import datetime as dt
import importlib
import io
import json
import sqlite3
import sys
from collections.abc import Callable
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from citebrief.contracts import CitebookFile, CitedeskFile, CitetallyFile
from citebrief.contracts.base import SourceFile

ROOT = Path(__file__).resolve().parent.parent
SISTERS = ROOT.parent
OUT = ROOT / "fixtures" / "snapshots"
CSV_NAME = "citetally_entries.csv"
DEFAULTS = {
    "citedesk": SISTERS / "citedesk" / "data" / "trial.db",
    "citebook": SISTERS / "citebook" / "data" / "citebook.db",
    "citetally": SISTERS / "citetally" / "data" / "citetally.db",
}
CSV_COLUMNS = (
    "entry_id", "document_id", "type", "vendor", "invoice_number", "po_number", "entry_date",
    "due_date", "currency", "subtotal", "tax", "shipping", "discount", "total", "category",
)  # fmt: skip
# Same guard as Citetally's export: a cell starting with one of these is read as a formula.
_FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")

Record = dict[str, Any]
Hits = Callable[[str], list[str]]


def connect_ro(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise FileNotFoundError(path)
    conn = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def citedesk_hits() -> Hits:
    """Citedesk's own emergency net (citedesk/safety.py), imported from the sibling repository."""
    repo = str(SISTERS / "citedesk")
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True  # no __pycache__ in the sister repository
    sys.path.insert(0, repo)
    try:
        module = importlib.import_module("citedesk.safety")
    finally:
        sys.path.remove(repo)
        sys.dont_write_bytecode = old
    hits: Hits = module.emergency_hits
    return hits


# ---- mapping: one function per source, rows to contract-shaped dicts ----------------------------


def citedesk_inquiries(conn: sqlite3.Connection, hits: Hits) -> list[Record]:
    reasons: dict[int, list[str]] = {}
    for row in conn.execute(
        "SELECT inquiry_id, reason_code FROM escalations WHERE resolved = 0 ORDER BY id"
    ):
        found = reasons.setdefault(row["inquiry_id"], [])
        if row["reason_code"] not in found:
            found.append(row["reason_code"])
    inquiries = []
    for row in conn.execute(
        "SELECT id, received_at, status, urgency, subject, body FROM inquiries ORDER BY id"
    ):
        text = f"{row['subject']}\n\n{row['body']}" if row["subject"] else row["body"]
        inquiries.append(
            {
                "id": str(row["id"]),
                "received_at": row["received_at"],
                "status": row["status"],
                "urgency": row["urgency"],
                "escalation_reasons": reasons.get(row["id"], []),
                "safety_patterns": hits(text),
                "text": text,
            }
        )
    return inquiries


def citebook_records(conn: sqlite3.Connection) -> Record:
    setting = conn.execute("SELECT value FROM settings WHERE key = 'zip_areas'").fetchone()
    zip_areas: dict[str, dict[str, str]] = json.loads(setting["value"]) if setting else {}
    bookings = [
        {
            "reference": row["reference"],
            "service_name": row["service_name"],
            "area": zip_areas.get(row["zip_code"], {}).get("area"),
            "status": row["status"],
            "starts_at": row["starts_at"],
            "ends_at": row["ends_at"],
            "hold_expires_at": row["hold_expires_at"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "conversation_id": row["conversation_id"],
        }
        for row in conn.execute(
            "SELECT b.reference, s.name AS service_name, c.zip_code, b.status, sl.starts_at,"
            " sl.ends_at, b.hold_expires_at, b.created_at, b.updated_at,"
            " (SELECT a.conversation_id FROM actions a WHERE a.booking_id = b.id"
            "  ORDER BY a.created_at DESC, a.id DESC LIMIT 1) AS conversation_id"
            " FROM bookings b JOIN services s ON s.code = b.service_code"
            " JOIN customers c ON c.id = b.customer_id LEFT JOIN slots sl ON sl.id = b.slot_id"
            " ORDER BY b.created_at, b.reference"
        )
    ]
    patterns: dict[str, list[str]] = {}
    for row in conn.execute(
        "SELECT m.conversation_id, f.detail FROM screen_flags f"
        " JOIN messages m ON m.id = f.message_id WHERE f.flag = 'EMERGENCY' ORDER BY m.seq"
    ):
        found = patterns.setdefault(row["conversation_id"], [])
        found.extend(name for name in json.loads(row["detail"]) if name not in found)
    actions = [
        {
            "id": row["id"],
            "action_type": row["action_type"],
            "status": row["status"],
            "escalation_reason": row["escalation_reason"],
            "booking_reference": row["reference"],
            "created_at": row["created_at"],
            "expires_at": row["expires_at"],
            "safety_patterns": patterns.get(row["conversation_id"], []),
            "text": row["summary"],
            "conversation_id": row["conversation_id"],
        }
        for row in conn.execute(
            "SELECT a.id, a.conversation_id, a.action_type, a.status, a.escalation_reason,"
            " b.reference, a.created_at, a.expires_at, a.summary"
            " FROM actions a LEFT JOIN bookings b ON b.id = a.booking_id"
            " ORDER BY a.created_at, a.id"
        )
    ]
    open_slots = [
        {"starts_at": row["starts_at"], "ends_at": row["ends_at"]}
        for row in conn.execute(
            "SELECT starts_at, ends_at FROM slots WHERE status = 'open' ORDER BY starts_at, id"
        )
    ]
    return {"bookings": bookings, "actions": actions, "open_slots": open_slots}


_ENTRY_SQL = (
    "SELECT e.*, d.status AS document_status, d.created_at AS received_at,"
    " COALESCE(v.name, e.vendor_name_raw) AS vendor, c.code AS category"
    " FROM entries e JOIN documents d ON d.id = e.document_id"
    " LEFT JOIN vendors v ON v.id = e.vendor_id LEFT JOIN categories c ON c.id = e.category_id"
    " ORDER BY e.id"
)


def citetally_entries(conn: sqlite3.Connection) -> list[Record]:
    failed: dict[int, list[str]] = {}
    for row in conn.execute(
        "SELECT document_id, check_code FROM checks WHERE passed = 0 AND overridden = 0"
        " ORDER BY document_id, id"
    ):
        failed.setdefault(row["document_id"], []).append(row["check_code"])
    return [
        {
            "document_id": str(row["document_id"]),
            "document_status": row["document_status"],
            "entry_type": row["entry_type"],
            # The vendor as Citetally's export names it: the matched vendor, else as printed.
            "vendor_name": row["vendor"],
            "invoice_number": row["invoice_number"],
            "entry_date": row["entry_date"],
            "due_date": row["due_date"],
            "currency": row["currency"],
            "total_cents": row["total_minor"],
            "received_at": row["received_at"],
            "failed_checks": failed.get(row["document_id"], []),
        }
        for row in conn.execute(_ENTRY_SQL)
    ]


def _cell(value: str | None) -> str:
    if not value:
        return ""
    return "'" + value if value.lstrip(" ").startswith(_FORMULA_STARTS) else value


def _amount(minor: int | None, *, credit: bool) -> str:
    if minor is None:
        return ""
    value = Decimal(minor).scaleb(-2)  # USD only (the contract allows no other currency)
    return f"{-value if credit and minor else value:f}"


def citetally_csv(conn: sqlite3.Connection) -> str:
    """Every entry of the snapshot in the entries_csv layout. Credit notes are negative."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for row in conn.execute(_ENTRY_SQL):
        credit = row["entry_type"] == "credit_note"
        writer.writerow(
            [
                str(row["id"]),
                str(row["document_id"]),
                row["entry_type"],
                _cell(row["vendor"]),
                _cell(row["invoice_number"]),
                _cell(row["po_number"]),
                row["entry_date"] or "",
                row["due_date"] or "",
                row["currency"] or "",
                *(
                    _amount(row[f"{name}_minor"], credit=credit)
                    for name in ("subtotal", "tax_total", "shipping", "discount", "total")
                ),
                _cell(row["category"]),
            ]
        )
    return buffer.getvalue()


# ---- validating and writing ---------------------------------------------------------------------


def validate(model: type[SourceFile], source: str, body: Record, at: dt.datetime) -> SourceFile:
    """Validate the JSON exactly as it will be written, so strict types apply to the file."""
    data = {"source": source, "snapshot_at": at.isoformat(), "synthetic": True, **body}
    return model.model_validate_json(json.dumps(data))


def build(source: str, conn: sqlite3.Connection, at: dt.datetime) -> dict[str, str]:
    """The files of one source, by name, validated and ready to write."""
    if source == "citedesk":
        body: Record = {"inquiries": citedesk_inquiries(conn, citedesk_hits())}
        snapshot = validate(CitedeskFile, source, body, at)
    elif source == "citebook":
        snapshot = validate(CitebookFile, source, citebook_records(conn), at)
    else:
        snapshot = validate(CitetallyFile, source, {"entries": citetally_entries(conn)}, at)
    files = {f"{source}.json": snapshot.model_dump_json(indent=2) + "\n"}
    if source == "citetally":
        files[CSV_NAME] = citetally_csv(conn)
    return files


def snapshot(paths: dict[str, Path], out: Path, at: dt.datetime) -> list[str]:
    """Write the files of each source into `out`; return the sources that failed.

    A failed source writes no file. The error class name is printed, not the error text, which
    can hold source values (logs hold IDs and codes only).
    """
    failed = []
    for source, path in paths.items():
        try:
            with closing(connect_ro(path)) as conn:
                files = build(source, conn, at)
        except (OSError, ImportError, sqlite3.Error, ValidationError) as error:
            failed.append(source)
            print(f"{source}: not written: {type(error).__name__}", file=sys.stderr)
            continue
        out.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (out / name).write_text(text, encoding="utf-8", newline="\n")
            print(f"Wrote {(out / name).as_posix()}")
    return failed


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="python -m tools.snapshot_sources")
    for source, default in DEFAULTS.items():
        parser.add_argument(f"--{source}", type=Path, default=default, metavar="PATH")
    parser.add_argument("--out", type=Path, default=OUT, metavar="FOLDER")
    args = parser.parse_args(argv)
    at = dt.datetime.now(dt.UTC).replace(microsecond=0)
    failed = snapshot({s: getattr(args, s) for s in DEFAULTS}, args.out, at)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
