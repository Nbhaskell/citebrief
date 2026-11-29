"""The brief built from live read-only snapshots of the sister databases (BRIEF-93, D-038)."""

import datetime as dt
import json
import sqlite3
from pathlib import Path

import pytest

import tools.snapshot_sources as snapshot_sources
from citebrief.__main__ import live, main
from tests.test_render import ENV
from tests.test_snapshots import AT, CITEBOOK, CITEDESK, CITETALLY
from tools.snapshot_sources import CSV_NAME, snapshot

DATE = dt.date(2026, 11, 24)


@pytest.fixture
def sisters(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    """Three tiny sister databases on disk. No sister repository is needed."""
    monkeypatch.setattr(snapshot_sources, "citedesk_hits", lambda: lambda text: [])
    paths = {}
    scripts = {"citedesk": CITEDESK, "citebook": CITEBOOK, "citetally": CITETALLY}
    for source, script in scripts.items():
        path = tmp_path / "sisters" / f"{source}.db"
        path.parent.mkdir(exist_ok=True)
        with sqlite3.connect(path) as conn:
            conn.executescript(script)
        conn.close()
        paths[source] = path
    return paths


def test_snapshot_writes_each_source_into_the_given_folder(
    sisters: dict[str, Path], tmp_path: Path
) -> None:
    out = tmp_path / "day"
    assert snapshot(sisters, out, AT) == []
    names = sorted(p.name for p in out.iterdir())
    assert names == sorted(["citedesk.json", "citebook.json", "citetally.json", CSV_NAME])


def test_a_missing_database_is_reported_and_not_written(
    sisters: dict[str, Path], tmp_path: Path
) -> None:
    sisters["citebook"] = tmp_path / "nowhere.db"
    out = tmp_path / "day"
    assert snapshot(sisters, out, AT) == ["citebook"]
    assert not (out / "citebook.json").exists()


def test_the_live_brief_reads_the_sisters_without_changing_them(
    sisters: dict[str, Path], tmp_path: Path
) -> None:
    before = {s: p.read_bytes() for s, p in sisters.items()}
    path = live(
        DATE,
        tmp_path / "briefs",
        no_model=True,
        env=ENV,
        paths=sisters,
        live_root=tmp_path / "live",
    )
    assert path == tmp_path / "briefs" / "2026-11-24.json"
    assert (tmp_path / "live" / "2026-11-24" / "citedesk.json").exists()
    statuses = {s["name"]: s["state"] for s in json.loads(path.read_text("utf-8"))["sources"]}
    assert statuses == {"citedesk": "ok", "citebook": "ok", "citetally": "ok"}
    assert {s: p.read_bytes() for s, p in sisters.items()} == before


def test_a_failed_source_shows_as_missing_not_as_an_old_snapshot(
    sisters: dict[str, Path], tmp_path: Path
) -> None:
    def run() -> Path:
        return live(
            DATE,
            tmp_path / "briefs",
            no_model=True,
            env=ENV,
            paths=sisters,
            live_root=tmp_path / "live",
        )

    run()
    sisters["citebook"] = tmp_path / "nowhere.db"
    path = run()
    assert not (tmp_path / "live" / "2026-11-24" / "citebook.json").exists()
    html = path.with_suffix(".html").read_text("utf-8")
    assert "<li>Citebook data is missing.</li>" in html


def test_the_live_command_reads_the_database_paths_it_is_given(
    sisters: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """BRIEF-94: a demo week uses its own databases; the defaults stay as in BRIEF-93."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("citebrief.__main__.load_env", lambda: ENV)
    args = ["live", "--date", "2026-11-24", "--no-model", "--out", "briefs"]
    for source, path in sisters.items():
        args += [f"--{source}", str(path)]
    assert main(args) == 0
    record = json.loads((tmp_path / "briefs" / "2026-11-24.json").read_text("utf-8"))
    assert {s["state"] for s in record["sources"]} == {"ok"}
