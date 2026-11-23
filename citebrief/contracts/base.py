"""Shared contract settings. Strict types: an int field refuses a float, so money stays in cents."""

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceFile(Contract):
    """Header of every source file in a day folder."""

    snapshot_at: AwareDatetime
    synthetic: Literal[True]


# Pattern names that mean a gas smell or a carbon monoxide alarm (rules S1 and S2).
# The same names are used by Citedesk (safety.py) and Citebook (screening.py).
GAS_CO_PATTERNS = frozenset({"gas_smell", "carbon_monoxide"})
