"""Providers and model settings (BRIEF-42, BRIEF-43, BRIEF-44). No model, GPU, or network."""

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import anthropic
import httpx2
import pytest

from citebrief.config import ConfigError, ModelSettings, load_env
from citebrief.providers import (
    FakeProvider,
    HostedProvider,
    ModelError,
    ModelUnavailable,
    OllamaProvider,
)
from citebrief.writer import BriefText

GOOD = {"items": [{"item": "citedesk:1", "text": "Call the customer back."}]}


# --- settings: one switch picks the provider; hosted is off by default (REQ-17) ---


def test_the_default_provider_is_local_ollama() -> None:
    assert ModelSettings.from_env({}) == ModelSettings()
    assert ModelSettings.from_env({}).model == "qwen3:8b"


def test_hosted_mode_stops_at_startup_without_both_switches() -> None:
    with pytest.raises(ConfigError, match="ALLOW_HOSTED"):
        ModelSettings.from_env({"CITEBRIEF_MODEL_PROVIDER": "hosted"})
    with pytest.raises(ConfigError, match="API_KEY"):
        ModelSettings.from_env(
            {"CITEBRIEF_MODEL_PROVIDER": "hosted", "CITEBRIEF_ALLOW_HOSTED": "true"}
        )
    on = ModelSettings.from_env(
        {
            "CITEBRIEF_MODEL_PROVIDER": "hosted",
            "CITEBRIEF_ALLOW_HOSTED": "true",
            "CITEBRIEF_HOSTED_API_KEY": "test-key",
        }
    )
    assert on.model == "claude-haiku-5-5"
    with pytest.raises(ConfigError):
        ModelSettings.from_env({"CITEBRIEF_MODEL_PROVIDER": "openai"})


def test_dot_env_fills_only_unset_values(tmp_path: Path) -> None:
    dot_env = tmp_path / ".env"
    dot_env.write_text("# note\nA=from-file\nB=from-file\nC=\n", encoding="utf-8")
    merged = load_env(dot_env, {"A": "from-env"})
    assert merged["A"] == "from-env" and merged["B"] == "from-file" and merged["C"] == ""


# --- fake ---


def test_fake_provider_replays_the_queue_and_validates_the_schema() -> None:
    fake = FakeProvider([GOOD, "not json", ModelUnavailable("down")])
    first = fake.generate_json(system="s", user="u", schema=BriefText)
    assert first.parsed is not None and first.parsed.items[0].item == "citedesk:1"
    assert fake.generate_json(system="s", user="u", schema=BriefText).parsed is None
    with pytest.raises(ModelUnavailable):
        fake.generate_json(system="s", user="u", schema=BriefText)
    with pytest.raises(ModelError):
        fake.generate_json(system="s", user="u", schema=BriefText)
    assert len(fake.calls) == 4


# --- Ollama ---


def test_ollama_request_turns_thinking_off_and_sends_the_schema() -> None:
    sent: list[dict[str, Any]] = []

    def transport(url: str, body: dict[str, Any], timeout: float) -> dict[str, Any]:
        sent.append(body)
        assert url == "http://127.0.0.1:11434/api/chat"
        return {
            "message": {"content": json.dumps(GOOD)},
            "prompt_eval_count": 50,
            "eval_count": 20,
            "total_duration": 3_000_000_000,
        }

    provider = OllamaProvider("http://127.0.0.1:11434/", "qwen3:8b", transport=transport)
    result = provider.generate_json(system="s", user="u", schema=BriefText, seed=7)
    body = sent[0]
    assert body["think"] is False and body["stream"] is False
    assert body["format"] == BriefText.model_json_schema()
    assert body["options"]["temperature"] == 0.0 and body["options"]["seed"] == 7
    assert result.parsed is not None and result.seed_used == 7
    assert (result.input_tokens, result.output_tokens, result.duration_ms) == (50, 20, 3000)


def test_ollama_reply_without_a_message_is_an_error() -> None:
    provider = OllamaProvider("http://x", "m", transport=lambda u, b, t: {"done": True})
    with pytest.raises(ModelError):
        provider.generate_json(system="s", user="u", schema=BriefText)


def test_ollama_needs_an_http_address() -> None:
    with pytest.raises(ValueError):
        OllamaProvider("127.0.0.1:11434", "m")


# --- hosted (a stand-in client; nothing leaves the machine) ---


class StubMessages:
    def __init__(self, replies: list[Any]) -> None:
        self.replies = replies
        self.requests: list[dict[str, Any]] = []

    def create(self, **request: Any) -> Any:
        self.requests.append(request)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class StubClient:
    def __init__(self, replies: list[Any]) -> None:
        self.messages = StubMessages(replies)

    def with_options(self, **_: Any) -> "StubClient":
        return self


def response(text: str, stop_reason: str = "end_turn") -> Any:
    return SimpleNamespace(
        stop_reason=stop_reason,
        content=[SimpleNamespace(type="text", text=text)],
        usage=SimpleNamespace(input_tokens=120, output_tokens=40),
    )


def test_hosted_request_has_no_temperature_and_caches_good_replies(tmp_path: Path) -> None:
    client = StubClient([response(json.dumps(GOOD))])
    provider = HostedProvider("claude-haiku-5-5", cache_dir=tmp_path, client=client)
    first = provider.generate_json(system="s", user="u", schema=BriefText)
    request = client.messages.requests[0]
    assert "temperature" not in request and "seed" not in request
    assert request["output_config"]["format"]["schema"] == BriefText.model_json_schema()
    assert first.parsed is not None and first.seed_used is None and not first.cached
    second = provider.generate_json(system="s", user="u", schema=BriefText)
    assert second.cached and second.raw == first.raw
    assert len(client.messages.requests) == 1  # the second answer came from the cache


def test_hosted_bad_or_refused_reply_is_not_cached(tmp_path: Path) -> None:
    client = StubClient([response("{}"), response("", stop_reason="refusal")])
    provider = HostedProvider("claude-haiku-5-5", cache_dir=tmp_path, client=client)
    assert provider.generate_json(system="s", user="u", schema=BriefText).parsed is None
    assert provider.generate_json(system="s", user="u", schema=BriefText).parsed is None
    assert not list(tmp_path.iterdir())


def test_hosted_connection_failure_names_the_kind_only(tmp_path: Path) -> None:
    failure = anthropic.APIConnectionError(request=httpx2.Request("POST", "https://example.com"))
    provider = HostedProvider("m", cache_dir=tmp_path, client=StubClient([failure]))
    with pytest.raises(ModelUnavailable, match="could not be reached"):
        provider.generate_json(system="secret source text", user="u", schema=BriefText)
