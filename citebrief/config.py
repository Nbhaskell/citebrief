"""Settings from the environment, with the defaults in docs/TRD.md Section 8."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

LINK_SOURCES = ("citedesk", "citebook", "citetally")


class ConfigError(Exception):
    """A setting is missing or invalid; the build stops at startup."""


@dataclass(frozen=True)
class Settings:
    reply_minutes_emergency: int = 30  # A6, rule D1
    reply_business_days: int = 1  # A6, rule D2
    outlier_cents: int = 25000  # A7, rule M2
    act_today_max: int = 5  # REQ-09
    link_base_citedesk: str = ""
    link_base_citebook: str = ""
    link_base_citetally: str = ""

    def link(self, source: str, source_id: str) -> str:
        base: str = getattr(self, f"link_base_{source}")
        return base + source_id

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        env = os.environ if env is None else env

        def value(name: str, default: int) -> int:
            raw = env.get(f"CITEBRIEF_{name}", "").strip()
            if not raw:
                return default
            try:
                number = int(raw)
            except ValueError as error:
                raise ConfigError(f"CITEBRIEF_{name} must be a whole number") from error
            if number < 0:
                raise ConfigError(f"CITEBRIEF_{name} must not be negative")
            return number

        links = {s: env.get(f"CITEBRIEF_LINK_BASE_{s.upper()}", "").strip() for s in LINK_SOURCES}
        missing = [s for s, base in links.items() if not base]
        if missing:
            raise ConfigError("link base not set for: " + ", ".join(missing))
        return cls(
            reply_minutes_emergency=value("REPLY_MINUTES_EMERGENCY", 30),
            reply_business_days=value("REPLY_BUSINESS_DAYS", 1),
            outlier_cents=value("OUTLIER_CENTS", 25000),
            act_today_max=value("ACT_TODAY_MAX", 5),
            link_base_citedesk=links["citedesk"],
            link_base_citebook=links["citebook"],
            link_base_citetally=links["citetally"],
        )
