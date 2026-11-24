"""The hosted model, Claude Haiku 5.5 through the Anthropic API (BRIEF-44, D-024).

Off by default: `ModelSettings.from_env` stops at startup unless `CITEBRIEF_ALLOW_HOSTED=true`
and an API key is set. Only synthetic data goes to this provider (charter Section 7).

The API rejects `temperature` and has no seed, so both are ignored here and `seed_used` is None.
Each reply is cached in `data/cache/`, keyed by the SHA-256 of everything that shapes it
(REQ-29), so a repeated run costs nothing. The API key is never cached, logged, or recorded.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import anthropic
from pydantic import BaseModel

from citebrief.providers.base import (
    ModelError,
    ModelResult,
    ModelTimeout,
    ModelUnavailable,
    ProviderName,
    parse_reply,
)

EFFORT = "low"  # short sentences from given facts; D-024
CACHE_DIR = Path("data/cache")


class HostedProvider:
    name: ProviderName = "hosted"

    def __init__(
        self,
        model: str,
        *,
        api_key: str | None = None,
        cache_dir: Path = CACHE_DIR,
        client: Any = None,  # an `anthropic.Anthropic`; tests pass a stand-in
    ) -> None:
        self.model = model
        self.cache_dir = cache_dir
        self._client = client if client is not None else anthropic.Anthropic(api_key=api_key)

    def _cache_path(self, request: dict[str, Any]) -> Path:
        digest = hashlib.sha256(json.dumps(request, sort_keys=True).encode("utf-8")).hexdigest()
        return self.cache_dir / f"{digest}.json"

    def generate_json[T: BaseModel](
        self,
        *,
        system: str,
        user: str,
        schema: type[T],
        temperature: float = 0.0,
        max_tokens: int = 2000,
        timeout_s: int = 120,
        seed: int | None = 0,
    ) -> ModelResult[T]:
        request: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "output_config": {
                "effort": EFFORT,
                "format": {"type": "json_schema", "schema": schema.model_json_schema()},
            },
        }
        path = self._cache_path(request)
        if path.exists():
            saved = json.loads(path.read_text(encoding="utf-8"))
            return ModelResult(
                parsed=parse_reply(schema, saved["raw"]),
                raw=saved["raw"],
                input_tokens=saved["input_tokens"],
                output_tokens=saved["output_tokens"],
                duration_ms=saved["duration_ms"],
                seed_used=None,
                cached=True,
            )
        started = time.monotonic()
        try:
            response = self._client.with_options(timeout=float(timeout_s)).messages.create(
                **request
            )
        except anthropic.APITimeoutError:
            raise ModelTimeout("The hosted model did not answer in time.") from None
        except anthropic.APIConnectionError:
            raise ModelUnavailable("The hosted model could not be reached.") from None
        except anthropic.APIStatusError as error:
            raise ModelUnavailable(f"The hosted model answered HTTP {error.status_code}.") from None
        duration_ms = int((time.monotonic() - started) * 1000)
        if response.stop_reason in ("refusal", "max_tokens"):
            raw = ""  # no usable JSON; counts as a failed check (TRD Section 14)
        else:
            raw = next((b.text for b in response.content if b.type == "text"), "")
        if not isinstance(raw, str):
            raise ModelError("The hosted model's reply had no text.")
        result = ModelResult(
            parsed=parse_reply(schema, raw),
            raw=raw,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            duration_ms=duration_ms,
            seed_used=None,
        )
        if result.parsed is not None:  # cache good replies only, so a retry can ask again
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            fields = ("raw", "input_tokens", "output_tokens", "duration_ms")
            path.write_text(json.dumps({f: getattr(result, f) for f in fields}), encoding="utf-8")
        return result
