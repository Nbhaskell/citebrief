"""The JSON record saved with each brief (REQ-18, BRIEF-47, TRD Section 10).

Each record names the prompt version, the provider and model, and the settings, so every brief
can be traced to what made it. E6 adds the check results, and E8 adds the HTML page.
"""

import dataclasses
import datetime as dt
from typing import Any

from pydantic import BaseModel

from citebrief.compute import DayResult
from citebrief.config import ModelSettings, Settings
from citebrief.items import SourceStatus
from citebrief.providers.hosted import EFFORT as HOSTED_EFFORT
from citebrief.writer import MAX_TOKENS, PROMPT_VERSION, SEED, TEMPERATURE, Written


class RecordItem(BaseModel):
    item: str
    group: str
    rule: str
    link: str
    gas_co: bool
    text: str | None  # None when the model was not called or its reply failed the schema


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
    model_error: str | None  # the error class name only, never text (REQ-19)
    seed_used: int | None
    input_tokens: int | None
    output_tokens: int | None
    duration_ms: int | None
    cached: bool
    act_today: list[RecordItem]
    overflow: int


def model_parameters(model_settings: ModelSettings) -> dict[str, Any]:
    """What was sent to the model; the hosted API takes no temperature or seed (D-024)."""
    if model_settings.provider == "hosted":
        return {"max_tokens": MAX_TOKENS, "effort": HOSTED_EFFORT}
    return {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE, "seed": SEED, "think": False}


def build_record(
    day: DayResult,
    settings: Settings,
    model_settings: ModelSettings,
    written: Written | None,
    model_error: str | None = None,
) -> BriefRecord:
    texts = written.texts if written and written.texts else {}
    result = written.result if written else None
    return BriefRecord(
        brief_date=day.clock.brief_date,
        as_of=day.clock.as_of,
        sources=day.collected.statuses,
        quiet=day.quiet,
        prompt_version=PROMPT_VERSION,
        provider=model_settings.provider,
        model=model_settings.model,
        settings={"rules": dataclasses.asdict(settings), "model": model_parameters(model_settings)},
        model_called=written is not None or model_error is not None,
        model_error=model_error,
        seed_used=result.seed_used if result else None,
        input_tokens=result.input_tokens if result else None,
        output_tokens=result.output_tokens if result else None,
        duration_ms=result.duration_ms if result else None,
        cached=result.cached if result else False,
        act_today=[
            RecordItem(
                item=r.key,
                group=r.hit.group,
                rule=r.hit.rule,
                link=r.item.link,
                gas_co=r.gas_co,
                text=texts.get(r.key),
            )
            for r in day.ranking.act_today
        ],
        overflow=day.ranking.overflow,
    )
