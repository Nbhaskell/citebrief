"""Stage 5: code checks on the model sentences (TRD Section 4.5, REQ-14). No check calls a model.

Each check is a pure function of the sentences, the ranked "Act today" items, and the brief date.
A sentence is compared only with the values of its own item.
"""

import datetime as dt
import re
from collections.abc import Callable
from dataclasses import dataclass

from citebrief.checks.values import DAY_MONTH, MONTH_DAY, RELATIVE, Allowed, allowed, parse
from citebrief.contracts.citebook import StaffAction
from citebrief.contracts.citedesk import Inquiry
from citebrief.rules.order import Ranked

URGENT = re.compile(r"\b(urgent|emergency|immediately|asap)\b", re.I)
URL = re.compile(r"https?://|www\.", re.I)
# A word joined by underscores is a raw code ("TOTAL_MATCH", "needs_review"), not owner words.
RAW_CODE = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# How source text introduces a person (BRIEF-104): "my name is Sam Okafor", "This is ...",
# "moved by ...", or a sign-off sentence that is only a name ("... send someone. Ruth Okonjo.").
_NAME = r"([A-Z][a-z'-]+(?: [A-Z][a-z'-]+){0,2})"
NAME_CUE = re.compile(rf"(?i:\b(?:my name is|this is|i am|i'm|moved by))\s+{_NAME}")
SIGN_OFF = re.compile(r"(?:^|[.?!]\s+)([A-Z][a-z'-]+(?: [A-Z][a-z'-]+){1,2})\.(?=\s|$)", re.M)
# A deadline in the present tense ("is due by", "expires at", "until"), not "was due by".
# "The deadline of Tue 8 Dec has passed" is correct, so "deadline of" is not a cue.
CURRENT_DEADLINE = re.compile(
    r"(?<!\bwas )(?<!\bpast )(?<!\bwere )"
    r"\b(?:due(?: by| on)?|expires?(?: on| at)?|ends?(?: on| at)?|until)\s+",
    re.I,
)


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


def source_names(r: Ranked) -> set[str]:
    """The words of each person's name that the item's own source text introduces."""
    record = r.item.record
    text = record.text if isinstance(record, Inquiry | StaffAction) else None
    if not text:
        return set()
    found = [m.group(1) for m in NAME_CUE.finditer(text)]
    found += [m.group(1) for m in SIGN_OFF.finditer(text)]
    found += [e.split("@")[0].replace("_", ".").replace("-", ".") for e in EMAIL.findall(text)]
    return {w.capitalize() for name in found for w in name.replace(".", " ").split() if len(w) > 1}


def copied_name(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """A sentence names no person from its source text and has no email address (BRIEF-104)."""
    failures = []
    for r, text, _ in _own(texts, ranked, today):
        names = source_names(r)
        if EMAIL.search(text) or any(re.search(rf"\b{re.escape(n)}\b", text) for n in names):
            failures.append(CheckFailure(r.key, "COPIED_NAME"))
    return failures


def passed_as_current(texts: Texts, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """A present-tense deadline ("is due by Tue 8 Dec") is not before today (BRIEF-104, R9)."""
    failures = []
    for r, text, _ in _own(texts, ranked, today):
        for m in CURRENT_DEADLINE.finditer(text):
            starts = (p.match(text, m.end()) for p in (DAY_MONTH, MONTH_DAY, RELATIVE))
            date = next((d for d in starts if d), None)
            if date and any(d < today for d in parse(date.group(0), today).dates):
                failures.append(CheckFailure(r.key, "PASSED_AS_CURRENT"))
                break
    return failures


CHECKS: tuple[Check, ...] = (
    number_mismatch,
    date_mismatch,
    unknown_link,
    missing_item,
    invented_urgency,
    raw_code,
    copied_name,
    passed_as_current,
)


def run_checks(texts: Texts | None, ranked: list[Ranked], today: dt.date) -> list[CheckFailure]:
    """All failures, sorted. A reply that failed the schema fails every item (TRD Section 14)."""
    if texts is None:
        return sorted(CheckFailure(r.key, "INVALID_OUTPUT") for r in ranked)
    return sorted({f for check in CHECKS for f in check(texts, ranked, today)})
