"""Citetally entries and checks (BRIEF-22). Names match citetally/docs/BACKEND_SCHEMA.md."""

import datetime as dt
from typing import Literal

from pydantic import AwareDatetime

from citebrief.contracts.base import Contract, SourceFile

DocumentStatus = Literal[
    "received",
    "read",
    "extracted",
    "needs_review",
    "approved",
    "rejected",
    "exported",
    "failed",
    "duplicate",
]
EntryType = Literal["invoice", "receipt", "credit_note"]
CheckCode = Literal[
    "REQUIRED_FIELDS",
    "VALUE_IN_DOCUMENT",
    "LINE_MATH",
    "SUBTOTAL_MATCH",
    "TAX_MATCH",
    "TOTAL_MATCH",
    "DUPLICATE_SUSPECT",
    "UNKNOWN_VENDOR",
    "AMOUNT_OUTLIER",
    "DATE_SANITY",
    "CURRENCY_CHECK",
    "LOW_READ_QUALITY",
    "AMBIGUOUS_FORMAT",
    "SUSPICIOUS_TEXT",
]

# Q-02: the review is finished for these statuses, so rules M1 and M3 skip the entry.
HANDLED: frozenset[DocumentStatus] = frozenset({"approved", "exported", "rejected", "duplicate"})


class Entry(Contract):
    document_id: str  # the link key in Citetally
    document_status: DocumentStatus
    entry_type: EntryType
    vendor_name: str  # a business, not a person
    invoice_number: str | None
    entry_date: dt.date | None
    due_date: dt.date | None
    currency: Literal["USD"]
    total_cents: int  # credit notes are stored positive, as in Citetally
    received_at: AwareDatetime  # document created_at
    failed_checks: list[CheckCode]  # passed = 0 and not overridden (Q-03)


class CitetallyFile(SourceFile):
    source: Literal["citetally"]
    entries: list[Entry]
