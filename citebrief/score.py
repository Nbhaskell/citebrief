"""Score briefs against their answer keys (REQ-24, charter Section 5, BRIEF-58).

Each brief is scored from its saved record and a fresh no-model computation of the same day (the
same code and the record's own rule settings). Item keys, codes, and counts only; no sentence text
goes into a score or a report (REQ-19).
"""

import re
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path

from citebrief.checks import run_checks
from citebrief.compute import DayResult, compute_day
from citebrief.config import Settings
from citebrief.contracts import AnswerKey
from citebrief.record import BriefRecord
from citebrief.render import render_brief
from citebrief.template import (
    GAS_CO_LINE,
    NOTHING_NEEDS_ACTION,
    overflow_line,
    since_lines,
)

WORD = re.compile(r"\S+")
PROSE_LIMIT = 300  # REQ-25: words in "Act today" and "Since yesterday"
# D-024: Claude Haiku 5.5 price in US dollars per 1M tokens, as micro-dollars per token.
HOSTED_INPUT_MICRO_USD_PER_TOKEN = 0.1
HOSTED_OUTPUT_MICRO_USD_PER_TOKEN = 0.5


def words(lines: list[str]) -> int:
    return sum(len(WORD.findall(line)) for line in lines)


@dataclass
class DayScore:
    date: str
    quiet_expected: bool
    urgent_expected: int
    urgent_shown: int
    safety_expected: int
    safety_first: int
    false_alarms: int
    quiet_correct: bool | None  # None on a day that is not quiet
    sentences: int
    sentences_pass_checks: int
    model_sentences: int
    first_pass: int
    prose_words: int
    page_words: int  # every visible word on the rendered page, footer included
    hosted_micro_usd: int
    misses: list[str] = field(default_factory=list)


def prose_lines(record: BriefRecord, day: DayResult) -> list[str]:
    lines = [i.text for i in record.act_today]
    lines += [GAS_CO_LINE for i in record.act_today if i.gas_co]
    lines += [t for t in (overflow_line(record.overflow), record.act_today_empty_text) if t]
    return lines + since_lines(day.since, day.missing_sources)


def page_word_count(html: str) -> int:
    """Visible words: the page text without the style block and the tags."""
    text = re.sub(r"<style>.*?</style>", " ", html, flags=re.S)
    text = unescape(re.sub(r"<[^>]+>", " ", text))
    return len(WORD.findall(text))


def score_day(day_dir: Path, record: BriefRecord) -> DayScore:
    key = AnswerKey.model_validate_json((day_dir / "answer_key.json").read_text(encoding="utf-8"))
    rules = {k: v for k, v in record.settings["rules"].items()}
    day = compute_day(day_dir, key.date, Settings(**rules))
    shown = [i.item for i in record.act_today]
    safety_block = [
        i.item for i in record.act_today[: sum(i.group == "safety" for i in record.act_today)]
    ]
    misses = [f"{key.date} {k} not in Act today" for k in key.act_today if k not in shown]
    misses += [
        f"{key.date} {k} not in the safety block" for k in key.safety if k not in safety_block
    ]
    alarms = [k for k in shown if k not in key.act_today]
    misses += [f"{key.date} {k} false alarm" for k in alarms]
    quiet_ok = None
    if key.quiet:
        quiet_ok = not shown and record.act_today_empty_text == NOTHING_NEEDS_ACTION
        if not quiet_ok:
            misses.append(f"{key.date} quiet day not shown as quiet")
    texts = {i.item: i.text for i in record.act_today}
    failed = {f.item for f in run_checks(texts, day.ranking.act_today, key.date)}
    first = record.attempts[0] if record.attempts else None
    first_failed = {f.item for f in first.failures} if first else set()
    micro_usd = 0.0
    if record.provider == "hosted":
        for a in record.attempts:
            if not a.cached:
                micro_usd += (a.input_tokens or 0) * HOSTED_INPUT_MICRO_USD_PER_TOKEN
                micro_usd += (a.output_tokens or 0) * HOSTED_OUTPUT_MICRO_USD_PER_TOKEN
    prose = words(prose_lines(record, day))
    return DayScore(
        date=key.date.isoformat(),
        quiet_expected=key.quiet,
        urgent_expected=len(key.act_today),
        urgent_shown=sum(k in shown for k in key.act_today),
        safety_expected=len(key.safety),
        safety_first=sum(k in safety_block for k in key.safety),
        false_alarms=len(alarms),
        quiet_correct=quiet_ok,
        sentences=len(shown),
        sentences_pass_checks=sum(k not in failed for k in shown),
        model_sentences=len(shown) if first else 0,
        first_pass=sum(k not in first_failed for k in shown) if first else 0,
        prose_words=prose,
        page_words=page_word_count(render_brief(record, day)),
        hosted_micro_usd=round(micro_usd),
        misses=misses,
    )


def _pct(part: int, whole: int) -> float | None:
    return None if whole == 0 else 100.0 * part / whole


@dataclass(frozen=True)
class Metric:
    name: str
    target: str
    value: str
    met: bool | None  # None when there is nothing to measure


def metrics(scores: list[DayScore], spend_limit_usd: float = 10.0) -> list[Metric]:
    """Each charter Section 5 metric against its target, in charter order."""
    n = len(scores)
    urgent = (sum(s.urgent_shown for s in scores), sum(s.urgent_expected for s in scores))
    safety = (sum(s.safety_first for s in scores), sum(s.safety_expected for s in scores))
    checked = (sum(s.sentences_pass_checks for s in scores), sum(s.sentences for s in scores))
    alarms = sum(s.false_alarms for s in scores)
    quiet = [s.quiet_correct for s in scores if s.quiet_correct is not None]
    long_briefs = sum(s.prose_words > PROSE_LIMIT for s in scores)
    cost = sum(s.hosted_micro_usd for s in scores) / 1_000_000

    def pct_metric(name: str, target: float, part_whole: tuple[int, int]) -> Metric:
        p = _pct(*part_whole)
        value = "n/a" if p is None else f"{p:.0f}% ({part_whole[0]}/{part_whole[1]})"
        return Metric(name, f"{target:.0f}%", value, None if p is None else p >= target)

    quiet_pct = _pct(sum(quiet), len(quiet))
    return [
        pct_metric('Planted urgent items shown in "Act today"', 100, urgent),
        pct_metric("Planted safety items shown first", 100, safety),
        pct_metric("Numbers and dates that match the data, after checks", 100, checked),
        Metric(
            "False alarms for each brief, on average",
            "1 or fewer",
            f"{alarms / n:.2f} ({alarms} in {n} briefs)" if n else "n/a",
            alarms / n <= 1 if n else None,
        ),
        Metric(
            "Quiet days shown as quiet",
            "90% or more",
            "n/a" if quiet_pct is None else f"{quiet_pct:.0f}% ({sum(quiet)}/{len(quiet)})",
            None if quiet_pct is None else quiet_pct >= 90,
        ),
        Metric(
            "Prose words for each brief (2-minute read)",
            f"{PROSE_LIMIT} or fewer in every brief",
            f"max {max((s.prose_words for s in scores), default=0)}; {long_briefs} over the limit",
            long_briefs == 0,
        ),
        Metric(
            "Hosted-model cost for the run",
            f"less than ${spend_limit_usd:.2f}",
            f"${cost:.4f}",
            cost < spend_limit_usd,
        ),
    ]


def extras(scores: list[DayScore]) -> list[tuple[str, str]]:
    """The REQ-24 measurements that have no target."""
    model = sum(s.model_sentences for s in scores)
    first = sum(s.first_pass for s in scores)
    quiet_alarms = sum(s.false_alarms for s in scores if s.quiet_expected)
    return [
        (
            "Highest false alarms in one brief",
            str(max((s.false_alarms for s in scores), default=0)),
        ),
        ("False alarms on quiet days", str(quiet_alarms)),
        (
            "First-pass accuracy (model sentences that passed with no retry)",
            "n/a" if not model else f"{100 * first / model:.0f}% ({first}/{model})",
        ),
        (
            "Highest page word count",
            str(max((s.page_words for s in scores), default=0)),
        ),
    ]


def report_markdown(title: str, header: list[tuple[str, str]], scores: list[DayScore]) -> str:
    """The evaluation report: each target, the extra measurements, and every miss."""
    out = [f"# {title}", ""]
    out += [f"- **{name}:** {value}" for name, value in header]
    out += ["", "## Charter targets", "", "| Metric | Target | Result | Met |", "|---|---|---|---|"]
    for m in metrics(scores):
        met = "n/a" if m.met is None else ("yes" if m.met else "**no**")
        out.append(f"| {m.name} | {m.target} | {m.value} | {met} |")
    out += ["", "## Other measurements (no target)", ""]
    out += [f"- {name}: {value}" for name, value in extras(scores)]
    misses = [m for s in scores for m in s.misses]
    out += ["", "## Misses", ""] + ([f"- {m}" for m in misses] or ["None."])
    return "\n".join(out) + "\n"
