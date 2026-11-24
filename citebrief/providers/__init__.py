"""Model providers. The writer only sees `ModelProvider` (CLAUDE.md rule 8)."""

import json
from collections.abc import Mapping
from pathlib import Path

from citebrief.providers.base import (
    ModelError,
    ModelProvider,
    ModelResult,
    ModelTimeout,
    ModelUnavailable,
    ProviderName,
)
from citebrief.providers.fake import FakeCall, FakeProvider
from citebrief.providers.hosted import HostedProvider
from citebrief.providers.ollama import OllamaProvider

__all__ = [
    "FakeCall",
    "FakeProvider",
    "HostedProvider",
    "ModelError",
    "ModelProvider",
    "ModelResult",
    "ModelTimeout",
    "ModelUnavailable",
    "OllamaProvider",
    "ProviderName",
    "build_provider",
]


def build_provider(
    provider: ProviderName, model: str, ollama_url: str, env: Mapping[str, str]
) -> ModelProvider:
    """The provider that the settings ask for. Call it only after `ModelSettings.from_env`."""
    if provider == "hosted":
        return HostedProvider(model, api_key=env["CITEBRIEF_HOSTED_API_KEY"].strip())
    if provider == "fake":  # replies from CITEBRIEF_FAKE_REPLIES, a JSON list (TRD Section 15)
        path = env.get("CITEBRIEF_FAKE_REPLIES", "").strip()
        return FakeProvider(json.loads(Path(path).read_text(encoding="utf-8")) if path else [])
    return OllamaProvider(ollama_url, model)
