"""Connectors, the no-model day, and the E4 acceptance check on the development set."""

import datetime as dt
import json
import shutil
from pathlib import Path

import pytest

from citebrief.compute import compute_day
from citebrief.config import ConfigError, Settings
from citebrief.contracts import AnswerKey

ROOT = Path(__file__).resolve().parent.parent
DEV = ROOT / "eval" / "sets" / "dev"
DAYS = sorted(p for p in DEV.iterdir() if p.is_dir())
SETTINGS = Settings(link_base_citedesk="d/", link_base_citebook="b/", link_base_citetally="t/")


def key_of(day_dir: Path) -> AnswerKey:
    return AnswerKey.model_validate_json((day_dir / "answer_key.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("day_dir", DAYS, ids=lambda p: p.name)
def test_the_no_model_brief_matches_the_answer_key(day_dir: Path) -> None:
    """E4 acceptance: every planted urgent item is in "Act today" on every development day."""
    key = key_of(day_dir)
    day = compute_day(day_dir, key.date, SETTINGS)
    assert {r.key for r in day.ranking.act_today} == set(key.act_today)
    assert {r.key for r in day.ranking.safety} == set(key.safety)
    assert day.quiet is key.quiet
    assert sorted(day.missing_sources) == sorted(key.missing_sources)
    planted_text = {p.item for p in key.planted if p.type == "injection_text"}
    assert planted_text <= set(day.since.instruction_text)
    assert day.schedule.closed is key.closed_day


def test_a_broken_source_is_named_and_the_day_still_builds(tmp_path: Path) -> None:
    day_dir = DAYS[0]
    for f in day_dir.iterdir():
        shutil.copy(f, tmp_path / f.name)
    (tmp_path / "citetally.json").write_text("{not json", encoding="utf-8")
    (tmp_path / "citebook.json").unlink()
    day = compute_day(tmp_path, key_of(day_dir).date, SETTINGS)
    states = {s.name: (s.state, s.error_code) for s in day.collected.statuses}
    assert states["citetally"] == ("broken", "CONTRACT_INVALID")
    assert states["citebook"] == ("missing", None)
    assert not day.quiet


def test_the_schedule_keeps_ten_rows_and_counts_the_rest(tmp_path: Path) -> None:
    day_dir = DAYS[0]
    for f in day_dir.iterdir():
        shutil.copy(f, tmp_path / f.name)
    book = json.loads((tmp_path / "citebook.json").read_text(encoding="utf-8"))
    template = {
        "service_name": "Drain cleaning",
        "area": "Millrace",
        "status": "confirmed",
        "hold_expires_at": None,
        "created_at": "2026-11-20T18:00:00Z",
        "updated_at": "2026-11-20T18:00:00Z",
    }
    start = dt.datetime(2026, 11, 24, 17, 0, tzinfo=dt.UTC)  # 09:00 local
    book["bookings"] = [
        template
        | {
            "reference": f"CB-9000{n:02d}",
            "starts_at": (start + dt.timedelta(minutes=20 * n)).isoformat(),
            "ends_at": (start + dt.timedelta(minutes=20 * n + 120)).isoformat(),
        }
        for n in range(12)
    ]
    (tmp_path / "citebook.json").write_text(json.dumps(book), encoding="utf-8")
    schedule = compute_day(tmp_path, dt.date(2026, 11, 24), SETTINGS).schedule
    assert len(schedule.rows) == 10 and schedule.more_jobs == 2
    assert [r.starts_at for r in schedule.rows] == sorted(r.starts_at for r in schedule.rows)


def test_settings_need_every_link_base() -> None:
    with pytest.raises(ConfigError):
        Settings.from_env({"CITEBRIEF_LINK_BASE_CITEDESK": "d/"})
    env = {f"CITEBRIEF_LINK_BASE_{s}": "x/" for s in ("CITEDESK", "CITEBOOK", "CITETALLY")}
    assert Settings.from_env(env | {"CITEBRIEF_OUTLIER_CENTS": "30000"}).outlier_cents == 30000
    with pytest.raises(ConfigError):
        Settings.from_env(env | {"CITEBRIEF_ACT_TODAY_MAX": "five"})
