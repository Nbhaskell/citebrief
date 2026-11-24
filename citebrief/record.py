"""The JSON record saved with each brief (REQ-18, TRD Section 10).

Each record names the prompt version, the provider and model, and the settings, so every brief
can be traced to what made it. It also holds each model attempt: its check failures (codes and
item keys only), its token counts, and its time. E8 adds the HTML page.
"""

import dataclasses
import datetime as dt
from typing import Any, Literal

from pydantic import BaseModel

from citebrief.compute import DayResult
from citebrief.config import ModelSettings, Settings
from citebrief.items import SourceStatus
from citebrief.pipeline import Outcome
from citebrief.providers.hosted import EFFORT as HOSTED_EFFORT
from citebrief.template import empty_act_today
from citebrief.writer import MAX_TOKENS, PROMPT_VERSION, SEED, TEMPERATURE


class RecordItem(BaseModel):
    item: str
    group: str
    rule: str
    link: str
    gas_co: bool
    text: str
    text_from: Literal["model", "template"]


class RecordFailure(BaseModel):
    item: str
    code: str


class RecordAttempt(BaseModel):
    failures: list[RecordFailure]
    error: str | None
    seed_used: int | None
    input_tokens: int | None
    output_tokens: int | None
    duration_ms: int | None
    cached: bool


class BriefRecord(BaseModel):
    brief_date: dt.date
    as_of: dt.datetime
    sources: list[SourceStatus]
    quiet: bool
    prompt_version: str
    provider: str
    model: str
    settings: dict[str, Any]
    model_called: bool
    attempts: list[RecordAttempt]
    warning: bool  # REQ-15: one or more sentences are template text after a failed retry
    fallback_items: list[str]
    act_today: list[RecordItem]
    act_today_empty_text: str | None  # REQ-16, from code; None when "Act today" has items
    overflow: int


def model_parameters(model_settings: ModelSettings) -> dict[str, Any]:
    """What was sent to the model; the hosted API takes no temperature or seed (D-024)."""
    if model_settings.provider == "hosted":
        return {"max_tokens": MAX_TOKENS, "effort": HOSTED_EFFORT}
    return {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE, "seed": SEED, "think": False}


def build_record(
    day: DayResult, settings: Settings, model_settings: ModelSettings, outcome: Outcome
) -> BriefRecord:
    ranked = day.ranking.act_today
    attempts = [
        RecordAttempt(
            failures=[RecordFailure(item=f.item, code=f.code) for f in a.failures],
            error=a.error,
            seed_used=a.result.seed_used if a.result else None,
            input_tokens=a.result.input_tokens if a.result else None,
            output_tokens=a.result.output_tokens if a.result else None,
            duration_ms=a.result.duration_ms if a.result else None,
            cached=a.result.cached if a.result else False,
        )
        for a in outcome.attempts
    ]
    model_text = bool(outcome.attempts)  # with no attempt, every sentence is template text
    return BriefRecord(
        brief_date=day.clock.brief_date,
        as_of=day.clock.as_of,
        sources=day.collected.statuses,
        quiet=day.quiet,
        prompt_version=PROMPT_VERSION,
        provider=model_settings.provider,
        model=model_settings.model,
        settings={"rules": dataclasses.asdict(settings), "model": model_parameters(model_settings)},
        model_called=model_text,
        attempts=attempts,
        warning=outcome.warning,
        fallback_items=outcome.fallback,
        act_today=[
            RecordItem(
                item=r.key,
                group=r.hit.group,
                rule=r.hit.rule,
                link=r.item.link,
                gas_co=r.gas_co,
                text=outcome.texts[r.key],
                text_from="model" if model_text and r.key not in outcome.fallback else "template",
            )
            for r in ranked
        ],
        act_today_empty_text=None if ranked else empty_act_today(day.missing_sources),
        overflow=day.ranking.overflow,
    )
