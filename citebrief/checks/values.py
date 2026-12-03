"""Read the values in a model sentence, and the values an item allows (TRD Section 4.5, D-026).

A sentence is read in a fixed order. Each match is blanked before the next step, so one piece of
text is read as one value only:

1. item keys ("citedesk:1042") and IDs ("CB-121419", "INV-91800");
2. dates ("Wed 25 Nov", "25 November", "Nov 25", "Friday", "today", "tomorrow"); a date with a clock
   time right after it ("Wed 25 Nov, 17:00", "today at 08:19") is also kept as a pair (BRIEF-87),
   and so is a time right before a date ("5 p.m. on Wed 25 Nov", "8:19 a.m. today") (BRIEF-105);
3. times ("17:00", "5 p.m.", "10am");
4. money ("$1,250", "$1,250.00", "1,250 dollars"), in integer cents;
5. the other whole numbers.
"""

import datetime as dt
import re
from dataclasses import dataclass, field

from citebrief.clock import TZ
from citebrief.contracts.citebook import Booking, StaffAction
from citebrief.contracts.citedesk import Inquiry
from citebrief.contracts.citetally import Entry
from citebrief.rules.order import Ranked

MONTHS = {
    m: i + 1
    for i, names in enumerate(
        (
            "jan january",
            "feb february",
            "mar march",
            "apr april",
            "may",
            "jun june",
            "jul july",
            "aug august",
            "sep sept september",
            "oct october",
            "nov november",
            "dec december",
        )
    )
    for m in names.split()
}
WEEKDAYS = {
    w: i
    for i, names in enumerate(
        (
            "mon monday",
            "tue tues tuesday",
            "wed wednesday",
            "thu thur thurs thursday",
            "fri friday",
            "sat saturday",
            "sun sunday",
        )
    )
    for w in names.split()
}
# "may" is a common verb ("it may be a duplicate"), so the month May must start with a capital.
_MONTH = (
    "("
    + "|".join(sorted((m for m in MONTHS if m != "may"), key=len, reverse=True))
    + r"|(?-i:May))\.?"
)
_WEEKDAY = "(" + "|".join(sorted(WEEKDAYS, key=len, reverse=True)) + r")\.?"

KEY = re.compile(r"\b(?:citedesk|citebook|citetally):[\w-]+", re.I)
ID = re.compile(r"\b[A-Z]{2,}-\d+\b")
DAY_MONTH = re.compile(rf"\b(?:{_WEEKDAY},?\s+)?(\d{{1,2}})(?:st|nd|rd|th)?\s+{_MONTH}(?!\w)", re.I)
MONTH_DAY = re.compile(rf"\b(?:{_WEEKDAY},?\s+)?{_MONTH}\s+(\d{{1,2}})(?:st|nd|rd|th)?\b", re.I)
_FULL_DAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"
WEEKDAY = re.compile(rf"\b({_FULL_DAYS})\b", re.I)  # bare short names ("sat", "wed") are words
RELATIVE = re.compile(r"\b(today|tomorrow|yesterday)\b", re.I)
CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})(?:\s*([ap])\.?m\.?)?(?!\w)", re.I)
# A clock time right after a date: ", 17:00", " at 8:19 a.m.".
PAIR_TIME = re.compile(r",?\s*(?:at\s+)?(\d{1,2}):(\d{2})(?:\s*([ap])\.?m\.?)?(?!\w)", re.I)
# A clock time right before a date: "5 p.m. on Wed 25 Nov", "8:19 a.m. today" (BRIEF-105).
# Not after a comma: in "Wed 25 Nov, 17:00, 26 Nov" the time belongs to the date before it.
TIME_BEFORE = re.compile(
    r"(?<![\w:])(?:(\d{1,2}):(\d{2})(?:\s*([ap])\.?m\.?)?|(\d{1,2})\s*([ap])\.?m\.?)(?:\s+on)?\s+$",
    re.I,
)
HOUR = re.compile(r"\b(\d{1,2})\s*([ap])\.?m\.?(?!\w)", re.I)
MONEY = re.compile(r"\$\s?(\d[\d,]*)(\.\d{1,2})?|\b(\d[\d,]*)(\.\d{1,2})?\s+dollars\b", re.I)
NUMBER = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")


@dataclass
class Parsed:
    keys: list[str] = field(default_factory=list)
    ids: list[str] = field(default_factory=list)
    dates: list[dt.date] = field(default_factory=list)
    weekdays: list[int] = field(default_factory=list)  # a weekday name with no date
    times: list[dt.time] = field(default_factory=list)
    pairs: list[tuple[dt.date, dt.time]] = field(default_factory=list)
    cents: list[int] = field(default_factory=list)
    numbers: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class Allowed:
    """The values one item may use in its sentence."""

    ids: frozenset[str]
    dates: frozenset[dt.date]
    times: frozenset[dt.time]
    pairs: frozenset[tuple[dt.date, dt.time]]
    cents: frozenset[int]
    numbers: frozenset[int]


def _near_year(month: int, day: int, today: dt.date, weekday: str | None = None) -> dt.date | None:
    """The date with that month and day that is nearest to today (a brief never names a year).

    A weekday, as in "Wed 11 Mar", picks the year it is true for, so a past due date reads as past
    (BRIEF-96).
    """
    options = []
    for year in (today.year - 1, today.year, today.year + 1):
        try:
            options.append(dt.date(year, month, day))
        except ValueError:
            continue
    if weekday:
        options = [d for d in options if d.weekday() == WEEKDAYS[weekday.lower()]] or options
    return min(options, key=lambda d: abs((d - today).days)) if options else None


def _hour(hour: int, minute: int, half: str | None) -> dt.time | None:
    if half:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if half.lower() == "p" else 0)
    return dt.time(hour, minute) if hour < 24 and minute < 60 else None


def _int(text: str) -> int:
    return int(text.replace(",", ""))


def _cents(whole: str, fraction: str | None) -> int:
    return _int(whole) * 100 + (int(fraction[1:].ljust(2, "0")) if fraction else 0)


def parse(sentence: str, today: dt.date) -> Parsed:
    out = Parsed()
    text = sentence

    def take(pattern: re.Pattern[str]) -> list[re.Match[str]]:
        nonlocal text
        found = list(pattern.finditer(text))
        for m in found:
            text = text[: m.start()] + " " * (m.end() - m.start()) + text[m.end() :]
        return found

    out.keys = [m.group(0).lower() for m in take(KEY)]
    out.ids = [m.group(0) for m in take(ID)]

    def add_date(date: dt.date | None, m: re.Match[str]) -> None:
        if date is None:
            return
        out.dates.append(date)
        if (t := PAIR_TIME.match(text, m.end())) and (
            time := _hour(int(t.group(1)), int(t.group(2)), t.group(3))
        ):
            out.pairs.append((date, time))
        elif b := TIME_BEFORE.search(text, 0, m.start()):
            hour, minute, half = (b[1], b[2], b[3]) if b[1] else (b[4], "0", b[5])
            if time := _hour(int(hour), int(minute), half):
                out.pairs.append((date, time))

    for m in take(DAY_MONTH):
        add_date(_near_year(MONTHS[m.group(3).lower()], int(m.group(2)), today, m[1]), m)
    for m in take(MONTH_DAY):
        add_date(_near_year(MONTHS[m.group(2).lower()], int(m.group(3)), today, m[1]), m)
    for m in take(RELATIVE):
        shift = {"today": 0, "tomorrow": 1, "yesterday": -1}[m.group(1).lower()]
        add_date(today + dt.timedelta(days=shift), m)
    out.weekdays = [WEEKDAYS[m.group(1).lower()] for m in take(WEEKDAY)]
    for m in take(CLOCK):
        if time := _hour(int(m.group(1)), int(m.group(2)), m.group(3)):
            out.times.append(time)
    for m in take(HOUR):
        if time := _hour(int(m.group(1)), 0, m.group(2)):
            out.times.append(time)
    for m in take(MONEY):
        whole, fraction = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        out.cents.append(_cents(whole, fraction))
    out.numbers = [_int(m.group(0).split(".")[0]) for m in take(NUMBER)]
    return out


def allowed(r: Ranked, today: dt.date) -> Allowed:
    """Values from the item's computed data and its own source strings, plus today's date."""
    item, record = r.item, r.item.record
    moments = [item.received_at, r.hit.deadline]
    dates: set[dt.date] = {today}
    ids = {item.source_id}
    strings: list[str | None] = []
    if isinstance(record, Inquiry):
        strings.append(record.text)
    elif isinstance(record, Booking):
        moments += [record.starts_at, record.hold_expires_at]
        ids.add(record.reference)
        strings += [record.service_name, record.area]
    elif isinstance(record, StaffAction):
        moments.append(record.expires_at)
        ids |= {record.id, record.booking_reference or ""}
        strings.append(record.text)
    elif isinstance(record, Entry):
        dates |= {d for d in (record.entry_date, record.due_date) if d}
        ids.add(record.invoice_number or "")
        strings += [record.vendor_name, record.invoice_number]
    local = [m.astimezone(TZ) for m in moments if m is not None]
    dates |= {m.date() for m in local}
    numbers = {int(i) for i in ids if i.isdigit()}  # a plain-number item ID, as in Citetally
    for s in strings:
        if s:  # numbers in the item's own source text, for example "2 bathrooms"
            numbers |= set(parse(s, today).numbers)
    return Allowed(
        ids=frozenset(i for i in ids if i),
        dates=frozenset(dates),
        times=frozenset(m.time().replace(second=0, microsecond=0) for m in local),
        pairs=frozenset((m.date(), m.time().replace(second=0, microsecond=0)) for m in local),
        cents=frozenset({item.amount_cents} if item.amount_cents is not None else set()),
        numbers=frozenset(numbers),
    )
