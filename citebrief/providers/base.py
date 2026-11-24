"""The one interface the writer uses to talk to a language model (TRD Section 5, BRIEF-42).

A provider takes a system message, a user message, and a Pydantic model for the reply. It returns
the reply with its token counts and timing. Providers never log or raise with prompt or reply
text: an error names the kind of failure only (REQ-19).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

from pydantic import BaseModel, ValidationError

ProviderName = Literal["ollama", "hosted", "fake"]


class ModelError(Exception):
    """The model could not be used. The message never holds source or prompt text."""


class ModelTimeout(ModelError):
    """The model did not answer in time."""


class ModelUnavailable(ModelError):
    """The model server is not reachable, refused the request, or is not set up."""


@dataclass(frozen=True)
class ModelResult[T: BaseModel]:
    parsed: T | None  # None when the reply does not match the schema
    raw: str  # the reply text exactly as returned
    input_tokens: int | None  # None when the provider does not report them
    output_tokens: int | None
    duration_ms: int | None
    seed_used: int | None  # None when the provider does not support a seed
    cached: bool = False  # True when the hosted provider answered from its cache


def parse_reply[T: BaseModel](schema: type[T], raw: str) -> T | None:
    """The reply as the schema model, or None when it is not valid JSON for that schema."""
    try:
        return schema.model_validate_json(raw)
    except ValidationError:
        return None


class ModelProvider(Protocol):
    name: ProviderName
    model: str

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
    ) -> ModelResult[T]: ...
