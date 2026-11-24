"""Settings from the environment, with the defaults in docs/TRD.md Section 8."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from citebrief.providers.base import ProviderName

LINK_SOURCES = ("citedesk", "citebook", "citetally")
PROVIDERS: tuple[ProviderName, ...] = ("ollama", "hosted", "fake")


class ConfigError(Exception):
    """A setting is missing or invalid; the build stops at startup."""


def load_env(path: Path = Path(".env"), env: Mapping[str, str] | None = None) -> dict[str, str]:
    """The environment, plus KEY=VALUE lines from `.env` where the environment has no value."""
    merged = dict(os.environ if env is None else env)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            key = key.strip()
            if sep and key and not key.startswith("#") and not merged.get(key):
                merged[key] = value.strip()
    return merged


@dataclass(frozen=True)
class ModelSettings:
    """Which model writes the sentences (TRD Sections 6 and 8). The API key is not kept here."""

    provider: ProviderName = "ollama"
    ollama_url: str = "http://127.0.0.1:11434"
    text_model: str = "qwen3:8b"
    hosted_model: str = "claude-haiku-5-5"  # D-024

    @property
    def model(self) -> str:
        return self.hosted_model if self.provider == "hosted" else self.text_model

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "ModelSettings":
        """Stop at startup on an unknown provider, or hosted mode without both switches (REQ-17)."""
        provider = env.get("CITEBRIEF_MODEL_PROVIDER", "").strip() or "ollama"
        if provider not in PROVIDERS:
            raise ConfigError("CITEBRIEF_MODEL_PROVIDER must be ollama, hosted, or fake")
        if provider == "hosted":
            if env.get("CITEBRIEF_ALLOW_HOSTED", "").strip().lower() != "true":
                raise ConfigError("hosted mode needs CITEBRIEF_ALLOW_HOSTED=true")
            if not env.get("CITEBRIEF_HOSTED_API_KEY", "").strip():
                raise ConfigError("hosted mode needs CITEBRIEF_HOSTED_API_KEY")
        return cls(
            provider=provider,
            ollama_url=env.get("OLLAMA_URL", "").strip() or cls.ollama_url,
            text_model=env.get("CITEBRIEF_TEXT_MODEL", "").strip() or cls.text_model,
            hosted_model=env.get("CITEBRIEF_HOSTED_MODEL", "").strip() or cls.hosted_model,
        )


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
