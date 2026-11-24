"""A model that returns prepared replies, so tests need no model, network, or GPU."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from citebrief.providers.base import ModelError, ModelResult, ProviderName, parse_reply


@dataclass(frozen=True)
class FakeCall:
    """What the writer sent, kept so tests can check the prompt and the data blocks."""

    system: str
    user: str
    schema: type[BaseModel]
    max_tokens: int


class FakeProvider:
    """Replies come from a queue: a dict (sent as JSON), a string (sent as is), or an exception."""

    name: ProviderName = "fake"
    model = "fake-model"

    def __init__(self, replies: list[dict[str, Any] | str | Exception] | None = None) -> None:
        self.replies: list[dict[str, Any] | str | Exception] = list(replies or [])
        self.calls: list[FakeCall] = []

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
        self.calls.append(FakeCall(system, user, schema, max_tokens))
        if not self.replies:
            raise ModelError("FakeProvider has no reply queued.")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        raw = reply if isinstance(reply, str) else json.dumps(reply)
        return ModelResult(
            parsed=parse_reply(schema, raw),
            raw=raw,
            input_tokens=(len(system) + len(user)) // 4,
            output_tokens=len(raw) // 4,
            duration_ms=1,
            seed_used=seed,
        )
