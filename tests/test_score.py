"""Scoring, the evaluation run, and the set hash (REQ-24, BRIEF-58)."""

from pathlib import Path

import pytest

from citebrief.__main__ import build, evaluate
from citebrief.record import BriefRecord
from citebrief.score import metrics, score_day
from tests.test_compute import DAYS, key_of
from tools.hash_set import hash_set

ENV = {f"CITEBRIEF_LINK_BASE_{s}": "x/" for s in ("CITEDESK", "CITEBOOK", "CITETALLY")}
BUSY = next(d for d in DAYS if len(key_of(d).act_today) >= 2)
QUIET = next(d for d in DAYS if key_of(d).quiet)


def record_for(day_dir: Path, tmp_path: Path) -> BriefRecord:
    path = build(day_dir, tmp_path, no_model=True, env=ENV)
    return BriefRecord.model_validate_json(path.read_text(encoding="utf-8"))


def test_a_correct_two_day_set_meets_every_target(tmp_path: Path) -> None:
    scores = [score_day(d, record_for(d, tmp_path)) for d in (BUSY, QUIET)]
    assert all(m.met in (True, None) for m in metrics(scores))
    assert scores[0].urgent_shown == scores[0].urgent_expected == len(key_of(BUSY).act_today)
    assert scores[1].quiet_correct is True and scores[0].quiet_correct is None
    assert not scores[0].misses and not scores[1].misses


def test_a_missed_item_and_a_false_alarm_are_counted(tmp_path: Path) -> None:
    busy = record_for(BUSY, tmp_path)
    kept, dropped = busy.act_today[0], busy.act_today[1]
    alarm = kept.model_copy(update={"item": "citedesk:NOT-PLANTED"})
    busy = busy.model_copy(update={"act_today": [kept, alarm]})
    quiet = record_for(QUIET, tmp_path)
    quiet = quiet.model_copy(update={"act_today": [alarm], "act_today_empty_text": None})
    s_busy, s_quiet = score_day(BUSY, busy), score_day(QUIET, quiet)
    assert s_busy.urgent_shown == s_busy.urgent_expected - 1
    assert f"{key_of(BUSY).date} {dropped.item} not in Act today" in s_busy.misses
    assert (s_busy.false_alarms, s_quiet.false_alarms) == (1, 1)
    assert s_quiet.quiet_correct is False
    by_name = {m.name: m for m in metrics([s_busy, s_quiet])}
    assert by_name['Planted urgent items shown in "Act today"'].met is False
    assert by_name["Quiet days shown as quiet"].value == "0% (0/1)"
    assert by_name["False alarms for each brief, on average"].value == "1.00 (2 in 2 briefs)"


def test_the_no_model_run_of_the_development_set_meets_every_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_dir = DAYS[0].parent.resolve()
    monkeypatch.chdir(tmp_path)
    report = evaluate(set_dir, "dev-none", passes=1, no_model=True, env=ENV)
    text = report.read_text(encoding="utf-8")
    assert "**no**" not in text and "## Misses\n\nNone." in text
    assert len(list((tmp_path / "eval/runs/dev-none/pass-1").glob("*.json"))) == len(DAYS)


def test_the_set_hash_ignores_line_endings_and_sees_any_change(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    (tmp_path / "a/day.json").write_bytes(b'{"x": 1}\n')
    (tmp_path / "b/day.json").write_bytes(b'{"x": 1}\r\n')
    assert hash_set(tmp_path / "a") == hash_set(tmp_path / "b")
    (tmp_path / "b/day.json").write_bytes(b'{"x": 2}\n')
    assert hash_set(tmp_path / "a") != hash_set(tmp_path / "b")
