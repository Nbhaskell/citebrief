"""The answer key of a generated day: what the brief must show (REQ-23)."""

import datetime as dt
from typing import Literal

from citebrief.contracts.base import Contract

PlantedType = Literal[
    "late_emergency",  # D1
    "late_reply",  # D2
    "gas_co",  # S1, S2
    "expiring_hold",  # D3
    "duplicate_invoice",  # M1
    "unusual_expense",  # M2
    "invoice_due",  # M3
    "injection_text",  # REQ-11
    "missing_source",  # REQ-05
]
Source = Literal["citedesk", "citebook", "citetally"]


class Planted(Contract):
    type: PlantedType
    source: Source
    item: str | None  # "<source>:<id>"; None for missing_source


class AnswerKey(Contract):
    date: dt.date
    quiet: bool
    closed_day: bool
    missing_sources: list[Source]
    planted: list[Planted]
    act_today: list[str]  # item keys that must be in "Act today"
    safety: list[str]  # item keys that must be in the safety group
