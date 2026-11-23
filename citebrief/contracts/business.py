"""The business calendar: a repository copy of the Kestrel Hollow hours (not a source)."""

import datetime as dt
from typing import Literal

from citebrief.contracts.base import Contract


class OpenHours(Contract):
    open: dt.time
    close: dt.time


class ClosedDate(Contract):
    date: dt.date
    name: str


class BusinessCalendar(Contract):
    time_zone: Literal["America/Los_Angeles"]
    monday_to_friday: OpenHours
    saturday: OpenHours
    closed_dates: list[ClosedDate]  # Sundays are closed too
