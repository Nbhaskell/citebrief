"""Ranking rules: one pure function per rule (docs/REQUIREMENTS.md Section 4)."""

import datetime as dt
from dataclasses import dataclass
from typing import Literal

from citebrief.clock import Clock
from citebrief.config import Settings

Group = Literal["safety", "money", "deadline"]


@dataclass(frozen=True)
class Context:
    clock: Clock
    settings: Settings


@dataclass(frozen=True)
class Hit:
    """A rule put the item in "Act today"."""

    rule: str  # "S1", "M2", "D3", ...
    group: Group
    deadline: dt.datetime | None  # UTC
    late: bool = False
    expired: bool = False
