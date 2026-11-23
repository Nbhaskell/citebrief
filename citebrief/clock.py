"""The as-of time and the business calendar (D-006, requirements Section 4).

Business days are Monday to Saturday, except closed dates. Close time is 17:00 on weekdays and
12:00 on Saturday. On a Sunday or a closed date, the end of today is 23:59:59.
"""

import datetime as dt
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo

from citebrief.contracts import BusinessCalendar

TZ = ZoneInfo("America/Los_Angeles")
AS_OF_TIME = dt.time(6, 0)
CALENDAR_PATH = (
    Path(__file__).resolve().parent.parent / "fixtures" / "business" / "kestrel_hollow.json"
)


def load_calendar(path: Path = CALENDAR_PATH) -> BusinessCalendar:
    return BusinessCalendar.model_validate_json(path.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Clock:
    calendar: BusinessCalendar
    brief_date: dt.date

    @property
    def as_of(self) -> dt.datetime:
        """06:00 local on the brief date, in UTC."""
        return dt.datetime.combine(self.brief_date, AS_OF_TIME, TZ).astimezone(dt.UTC)

    def is_business_day(self, day: dt.date) -> bool:
        closed = {c.date for c in self.calendar.closed_dates}
        return day.weekday() != 6 and day not in closed

    def close_time(self, day: dt.date) -> dt.datetime | None:
        """Today's close in UTC, or None on a Sunday or closed date."""
        if not self.is_business_day(day):
            return None
        hours = self.calendar.saturday if day.weekday() == 5 else self.calendar.monday_to_friday
        return dt.datetime.combine(day, hours.close, TZ).astimezone(dt.UTC)

    @property
    def end_of_today(self) -> dt.datetime:
        close = self.close_time(self.brief_date)
        if close is not None:
            return close
        return dt.datetime.combine(self.brief_date, dt.time(23, 59, 59), TZ).astimezone(dt.UTC)

    def next_business_day(self, day: dt.date) -> dt.date:
        day += dt.timedelta(days=1)
        while not self.is_business_day(day):
            day += dt.timedelta(days=1)
        return day

    def same_time_business_days_later(self, moment: dt.datetime, days: int) -> dt.datetime:
        """The same local clock time, `days` business days after the local date of `moment`."""
        here = moment.astimezone(TZ)
        day = here.date()
        for _ in range(days):
            day = self.next_business_day(day)
        return dt.datetime.combine(day, here.time(), TZ).astimezone(dt.UTC)

    def local_date(self, moment: dt.datetime) -> dt.date:
        return moment.astimezone(TZ).date()

    def day_close_or_end(self, day: dt.date) -> dt.datetime:
        """17:00 local on `day`: the deadline of an invoice due that day (rule M3)."""
        return dt.datetime.combine(day, dt.time(17, 0), TZ).astimezone(dt.UTC)
