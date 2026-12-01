"""Stage 5: code checks on the model sentences (TRD Section 4.5, REQ-14). No check calls a model.

Each check is a pure function of the sentences, the ranked "Act today" items, and the brief date.
A sentence is compared only with the values of its own item.
"""

import datetime as dt
import re
from collections.abc import Callable
from dataclasses import dataclass

from citebrief.checks.values import Allowed, allowed, parse
from citebrief.rules.order import Ranked

URGENT = re.compile(r"\b(urgent|emergency|immediately|asap)\b", re.I)
URL = re.compile(r"https?://|www\.", re.I)
# A word joined by underscores is a raw code ("TOTAL_MATCH", "needs_review"), not owner words.
RAW_CODE = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b")


@dataclass(frozen=True, order=True)
class CheckFailure:
    item: str  # the item key; codes and keys only, never sentence text (REQ-19)
    code: str


Texts = dict[str, str]
Check = Callable[[Texts, list[Ranked], dt.date], list[CheckFailure]]


def _own(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[tuple[Ranked, str, Allowed]]:
    return [(r, texts[r.key], allowed(r, today)) for r in ranked if texts.get(r.key)]


def number_mismatch(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """Each money value, number, and ID in a sentence is a value of that item."""
    failures = []
    for r, text, ok in _own(texts, ranked, today):
        p = parse(text, today)
        wrong = (
            any(c not in ok.cents for c in p.cents)
            or any(n not in ok.numbers for n in p.numbers)
            or any(i not in ok.ids for i in p.ids)
        )
        if wrong:
            failures.append(CheckFailure(r.key, "NUMBER_MISMATCH"))
    return failures


def date_mismatch(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """Each date, weekday, and time in a sentence is a date or time of that item, or today.

    A date with a time right after it must also be one moment of the item (BRIEF-87).
    """
    failures = []
    for r, text, ok in _own(texts, ranked, today):
        p = parse(text, today)
        wrong = (
            any(d not in ok.dates for d in p.dates)
            or any(w not in {d.weekday() for d in ok.dates} for w in p.weekdays)
            or any(t not in ok.times for t in p.times)
            or any(pair not in ok.pairs for pair in p.pairs)
        )
        if wrong:
            failures.append(CheckFailure(r.key, "DATE_MISMATCH"))
    return failures


def unknown_link(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """Each item key, in the output or in a sentence, is a ranked "Act today" item; no URLs."""
    known = {r.key for r in ranked}
    failures = [CheckFailure(key, "UNKNOWN_LINK") for key in texts if key not in known]
    for key, text in texts.items():
        if key in known and (
            URL.search(text) or any(k not in known for k in parse(text, today).keys)
        ):
            failures.append(CheckFailure(key, "UNKNOWN_LINK"))
    return failures


def missing_item(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """Each "Act today" item has a sentence."""
    return [CheckFailure(r.key, "MISSING_ITEM") for r in ranked if not texts.get(r.key, "").strip()]


def invented_urgency(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """An urgent word is only on a safety, late, or expired item."""
    failures = []
    for r in ranked:
        urgent = r.hit.group == "safety" or r.hit.late or r.hit.expired
        if not urgent and URGENT.search(texts.get(r.key, "")):
            failures.append(CheckFailure(r.key, "INVENTED_URGENCY"))
    return failures


def raw_code(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """A sentence has no raw code, except an ID of its own item (BRIEF-103, D-047)."""
    return [
        CheckFailure(r.key, "RAW_CODE")
        for r, text, ok in _own(texts, ranked, today)
        if any(m.group(0) not in ok.ids for m in RAW_CODE.finditer(text))
    ]


CHECKS: tuple[Check, ...] = (
    number_mismatch,
    date_mismatch,
    unknown_link,
    missing_item,
    invented_urgency,
    raw_code,
)


def run_checks(texts: Texts | None, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """All failures, sorted. A reply that failed the schema fails every item (TRD Section 14)."""
    if texts is None:
        return sorted(CheckFailure(r.key, "INVALID_OUTPUT") for r in ranked)
    return sorted({f for check in CHECKS for f in check(texts, ranked, today)})
