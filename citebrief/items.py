"""The common item format that every connector produces (BRIEF-29, TRD Section 5)."""

import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict

from citebrief.contracts.citebook import Booking, StaffAction
from citebrief.contracts.citedesk import Inquiry
from citebrief.contracts.citetally import Entry

Source = Literal["citedesk", "citebook", "citetally"]
SourceRecord = Inquiry | Booking | StaffAction | Entry


class BriefItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: Source
    source_id: str
    kind: Literal["inquiry", "booking", "action", "entry"]
    received_at: dt.datetime  # UTC
    amount_cents: int | None
    flags: list[str]  # copied from the source
    record: SourceRecord  # the typed contract record that the rules read
    text: str | None  # untrusted; goes only into data blocks
    link: str

    @property
    def key(self) -> str:
        return f"{self.source}:{self.source_id}"


class SourceStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: Source
    state: Literal["ok", "missing", "broken"]
    error_code: str | None = None
