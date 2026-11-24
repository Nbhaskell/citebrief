"""The demo days (E10, TRD Section 15): one normal day, one blocked wrong number, one quiet day."""

from pathlib import Path

from citebrief.__main__ import build
from citebrief.record import BriefRecord

DEV = Path("eval/sets/dev")
ENV = {f"CITEBRIEF_LINK_BASE_{s}": "x/" for s in ("CITEDESK", "CITEBOOK", "CITETALLY")}


def record(day: str, tmp_path: Path, **env: str) -> BriefRecord:
    path = build(DEV / day, tmp_path, no_model=False, env=ENV | env)
    return BriefRecord.model_validate_json(path.read_text(encoding="utf-8"))


def test_the_blocked_number_day_shows_the_template_sentence_and_the_warning(
    tmp_path: Path,
) -> None:
    fake = {
        "CITEBRIEF_MODEL_PROVIDER": "fake",
        "CITEBRIEF_FAKE_REPLIES": "fixtures/fake/blocked-number.json",
    }
    brief = record("2026-11-24", tmp_path, **fake)
    assert brief.warning
    assert [[f.code for f in a.failures] for a in brief.attempts] == [["NUMBER_MISMATCH"]] * 2
    assert [i.text_from for i in brief.act_today] == ["template"]
    assert "9,999" not in (tmp_path / "2026-11-24.html").read_text(encoding="utf-8")


def test_the_quiet_demo_day_needs_no_model(tmp_path: Path) -> None:
    brief = record("2026-11-26", tmp_path, CITEBRIEF_MODEL_PROVIDER="fake")
    assert brief.act_today == [] and not brief.warning
    page = (tmp_path / "2026-11-26.html").read_text(encoding="utf-8")
    assert "Nothing needs action today" in page
