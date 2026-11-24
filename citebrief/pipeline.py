"""Write, check, retry once, then fall back to template text (TRD Section 4.5, D-013, BRIEF-54).

A sentence that passes its checks on either attempt is kept. A sentence that fails twice is
replaced by the fixed no-model sentence for its item, and the brief shows the warning banner.
"""

from dataclasses import dataclass, field

from citebrief.checks import CheckFailure, run_checks
from citebrief.clock import Clock
from citebrief.log import event
from citebrief.providers import ModelError, ModelProvider, ModelResult
from citebrief.rules.order import Ranked
from citebrief.template import item_sentence
from citebrief.writer import BriefText, write

ATTEMPTS = 2  # the first try and one retry (REQ-15)


@dataclass(frozen=True)
class Attempt:
    failures: list[CheckFailure]
    error: str | None = None  # the error class name only, never text (REQ-19)
    result: ModelResult[BriefText] | None = None


@dataclass
class Outcome:
    texts: dict[str, str]  # one sentence for each "Act today" item key
    attempts: list[Attempt] = field(default_factory=list)
    fallback: list[str] = field(default_factory=list)  # item keys with template text

    @property
    def warning(self) -> bool:
        return bool(self.fallback)


def write_checked(ranked: list[Ranked], clock: Clock, provider: ModelProvider) -> Outcome:
    attempts: list[Attempt] = []
    passed: dict[str, str] = {}
    failures: list[CheckFailure] = []
    for n in range(1, ATTEMPTS + 1):
        try:
            written = write(ranked, clock.as_of, provider, failures or None)
        except ModelError as error:
            failures = [CheckFailure(r.key, "MODEL_ERROR") for r in ranked]
            attempts.append(Attempt(failures, type(error).__name__))
            event("model_attempt", attempt=n, error=type(error).__name__)
            continue
        failures = run_checks(written.texts, ranked, clock.brief_date)
        attempts.append(Attempt(failures, None, written.result))
        event(
            "model_attempt",
            attempt=n,
            provider=provider.name,
            failures=len(failures),
            duration_ms=written.result.duration_ms,
            cached=written.result.cached,
        )
        for f in failures:
            event("check_failure", attempt=n, item=f.item, code=f.code)
        failed = {f.item for f in failures}
        for r in ranked:
            text = (written.texts or {}).get(r.key)
            if text and r.key not in failed and r.key not in passed:
                passed[r.key] = text
        if all(r.key in passed for r in ranked):
            break
    texts = {r.key: passed.get(r.key) or item_sentence(r.item, r.hit) for r in ranked}
    fallback = [r.key for r in ranked if r.key not in passed]
    for key in fallback:
        event("template_text", item=key)
    return Outcome(texts, attempts, fallback)
