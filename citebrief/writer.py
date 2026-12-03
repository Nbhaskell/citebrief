"""Stage 4: the model writes the "Act today" sentences (TRD Section 4.4, BRIEF-45, BRIEF-46).

The model gets facts that code computed, as JSON: values that a sentence may use are already
formatted (money, dates, times), so the model copies and never calculates. Source text goes only
inside marked data blocks (REQ-13). Code removes every `<` and `>` from source text first, so
source text cannot make or close a block. Links are not the model's job: code adds them per item.
"""

import datetime as dt
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from citebrief.checks import CheckFailure
from citebrief.clock import TZ
from citebrief.contracts.citebook import Booking, StaffAction
from citebrief.contracts.citedesk import Inquiry
from citebrief.contracts.citetally import Entry
from citebrief.providers import ModelProvider, ModelResult
from citebrief.rules.order import Ranked

PROMPT_VERSION = (
    "brief_v4"  # the file name in prompts/; each change is a Jira ticket labelled "prompt"
)
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
TEMPERATURE = 0.0
SEED = 0
MAX_TOKENS = 2000


class ItemText(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item: str
    text: str


class BriefText(BaseModel):
    """The reply schema that the provider sends to the model and validates."""

    model_config = ConfigDict(extra="forbid")

    items: list[ItemText]


@dataclass(frozen=True)
class Written:
    texts: dict[str, str] | None  # item key -> sentences; None when the reply fails the schema
    result: ModelResult[BriefText]


def format_money(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def format_date(day: dt.date) -> str:
    return f"{day:%a} {day.day} {day:%b}"


def clock_12(moment: dt.datetime | dt.time) -> str:
    """A 12-hour time, "8:19 a.m.", so morning cannot be read as evening (BRIEF-101)."""
    half = "a.m." if moment.hour < 12 else "p.m."
    return f"{moment.hour % 12 or 12}:{moment.minute:02d} {half}"


def format_time(moment: dt.datetime) -> str:
    local = moment.astimezone(TZ)
    return f"{format_date(local.date())}, {clock_12(local)}"


def _clean(text: str) -> str:
    return text.replace("<", "").replace(">", "")


# Why each rule put the item in "Act today", in plain words, so the sentence says the point.
REASONS = {
    "S1": "Safety report: a possible danger at a customer's home.",
    "M1": "Possible duplicate invoice: check it before it is paid.",
    "M2": "The invoice amount is much higher than usual: check it before it is approved.",
    "M3": "The invoice is due by the deadline.",
    "M3_late": "The invoice is past its due date.",
    "D2": "The customer has had no reply. The reply was due at the deadline, which has passed.",
    "D3": "The hold or staff action expires at the deadline.",
}


# Citetally check codes in owner words: the model copies what it is given (BRIEF-103, D-047).
CHECK_WORDS = {
    "REQUIRED_FIELDS": "a required field is missing",
    "VALUE_IN_DOCUMENT": "a value was not found in the document",
    "LINE_MATH": "the line amounts do not add up",
    "SUBTOTAL_MATCH": "the subtotal does not match",
    "TAX_MATCH": "the tax does not match",
    "TOTAL_MATCH": "the total does not match",
    "DUPLICATE_SUSPECT": "it may be a duplicate",
    "UNKNOWN_VENDOR": "the vendor is not known",
    "AMOUNT_OUTLIER": "the amount is much higher than usual",
    "DATE_SANITY": "a date looks wrong",
    "CURRENCY_CHECK": "the currency needs a check",
    "LOW_READ_QUALITY": "the document was hard to read",
    "AMBIGUOUS_FORMAT": "the document layout is unclear",
    "SUSPICIOUS_TEXT": "the document has unusual text",
}


def _words(value: str | None) -> str | None:
    """A status such as "needs_review" as words, so no code reaches the model."""
    return value.replace("_", " ") if value else value


def facts(r: Ranked) -> dict[str, Any]:
    """The computed facts for one item. No source text: that goes in the data block."""
    item, hit = r.item, r.hit
    out: dict[str, Any] = {
        "item": item.key,
        "source": item.source,
        "kind": item.kind,
        "group": hit.group,
        "reason": REASONS[f"{hit.rule}_late" if hit.rule == "M3" and hit.late else hit.rule],
        "late": hit.late,
        "expired": hit.expired,
        "deadline": format_time(hit.deadline) if hit.deadline else None,
        "amount": format_money(item.amount_cents) if item.amount_cents is not None else None,
        "received": format_time(item.received_at),
    }
    record = item.record
    if isinstance(record, Inquiry):
        out |= {"urgency": record.urgency, "status": _words(record.status)}
    elif isinstance(record, Booking):
        starts = format_time(record.starts_at) if record.starts_at else None
        out |= {"reference": record.reference, "status": _words(record.status), "starts": starts}
    elif isinstance(record, StaffAction):
        out |= {
            "action_type": _words(record.action_type),
            "status": _words(record.status),
            "booking_reference": record.booking_reference,
        }
    elif isinstance(record, Entry):
        due = format_date(record.due_date) if record.due_date else None
        out |= {
            "entry_type": _words(record.entry_type),
            "status": _words(record.document_status),
            "due_date": due,
            "failed_checks": [CHECK_WORDS[c] for c in record.failed_checks],
        }
    return out


def data_block(r: Ranked) -> str | None:
    """Source strings for one item inside the data-block markers, or None when there are none."""
    record = r.item.record
    fields: dict[str, str | None] = {}
    if isinstance(record, Inquiry | StaffAction):
        fields["text"] = record.text
    elif isinstance(record, Booking):
        fields = {"service": record.service_name, "area": record.area}
    elif isinstance(record, Entry):
        fields = {"vendor": record.vendor_name, "invoice_number": record.invoice_number}
    lines = [f"{name}: {_clean(value)}" for name, value in fields.items() if value]
    if not lines:
        return None
    key = _clean(r.item.key).replace('"', "")
    return "\n".join([f'<<<DATA item="{key}">>>', *lines, "<<<END DATA>>>"])


def build_prompt(ranked: list[Ranked], as_of: dt.datetime) -> tuple[str, str]:
    """The system prompt (the prompt file) and the user message (now, facts, data blocks)."""
    system = (PROMPTS_DIR / f"{PROMPT_VERSION}.md").read_text(encoding="utf-8")
    blocks = [b for r in ranked if (b := data_block(r)) is not None]
    facts_json = json.dumps([facts(r) for r in ranked], indent=1)
    user = f"NOW: {format_time(as_of)}\n\nFACTS:\n{facts_json}"
    if blocks:
        user += "\n\nDATA:\n" + "\n\n".join(blocks)
    return system, user


# What to fix for each failed check, sent with the retry (REQ-15). Codes and item keys only.
RETRY_HINTS = {
    "NUMBER_MISMATCH": "use only the numbers, money amounts, and IDs in the facts",
    "DATE_MISMATCH": "use only the dates and times in the facts",
    "UNKNOWN_LINK": "use only the item keys in FACTS, and write no web addresses",
    "MISSING_ITEM": "write a sentence for every item",
    "INVENTED_URGENCY": "remove urgent words: this item is not safety, late, or expired",
    "RAW_CODE": "write plain words, not codes or words joined by underscores",
    "COPIED_NAME": "write no person's name or email address; write 'the customer' instead",
    "PASSED_AS_CURRENT": "this deadline has passed: write 'was due', not 'is due'",
    "INVALID_OUTPUT": "return JSON in the required format",
    "MODEL_ERROR": "return JSON in the required format",
}


def retry_note(failures: list[CheckFailure]) -> str:
    lines = [f"- {f.item}: {f.code}: {RETRY_HINTS[f.code]}" for f in failures]
    return "\n\nYOUR LAST ANSWER FAILED THESE CHECKS. Write all items again and fix them:\n" + (
        "\n".join(lines)
    )


def write(
    ranked: list[Ranked],
    as_of: dt.datetime,
    provider: ModelProvider,
    failures: list[CheckFailure] | None = None,
) -> Written:
    """One model call for all "Act today" items; `failures` makes it the retry (pipeline.py)."""
    system, user = build_prompt(ranked, as_of)
    if failures:
        user += retry_note(failures)
    result = provider.generate_json(
        system=system,
        user=user,
        schema=BriefText,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        seed=SEED,
    )
    texts = None if result.parsed is None else {i.item: i.text for i in result.parsed.items}
    return Written(texts=texts, result=result)
