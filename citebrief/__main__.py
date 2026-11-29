"""Command line (TRD Section 7): `python -m citebrief build --day <day folder> [--no-model]`.

The day folder name is the brief date, as in eval/sets/dev/2026-12-01. The provider comes from
CITEBRIEF_MODEL_PROVIDER (one setting, E5). The JSON record goes to out/briefs/<date>.json.
"""

import argparse
import datetime as dt
import logging
import sys
from pathlib import Path

from citebrief.compute import compute_day
from citebrief.config import ConfigError, ModelSettings, Settings, load_env
from citebrief.log import event
from citebrief.pipeline import Outcome, write_checked
from citebrief.providers import build_provider
from citebrief.record import BriefRecord, build_record
from citebrief.render import render_brief, render_index
from citebrief.score import report_markdown, score_day
from citebrief.template import item_sentence
from citebrief.writer import PROMPT_VERSION
from tools.hash_set import hash_set
from tools.snapshot_sources import CSV_NAME, DEFAULTS, snapshot

LIVE = Path("out/live")


def build(day_dir: Path, out_dir: Path, *, no_model: bool, env: dict[str, str]) -> Path:
    settings = Settings.from_env(env)
    model_settings = ModelSettings.from_env(env)
    day = compute_day(day_dir, dt.date.fromisoformat(day_dir.name), settings)
    ranked = day.ranking.act_today
    for s in day.collected.statuses:
        event("source", name=s.name, state=s.state, error_code=s.error_code)
    event(
        "ranked",
        date=day.clock.brief_date.isoformat(),
        act_today=len(ranked),
        overflow=day.ranking.overflow,
        quiet=day.quiet,
    )
    if ranked and not no_model:  # quiet-day text comes from code (REQ-16)
        provider = build_provider(
            model_settings.provider, model_settings.model, model_settings.ollama_url, env
        )
        outcome = write_checked(ranked, day.clock, provider)
    else:  # the no-model brief (E4 baseline): template text, no warning
        outcome = Outcome({r.key: item_sentence(r.item, r.hit) for r in ranked})
    record = build_record(day, settings, model_settings, outcome)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{record.brief_date.isoformat()}.json"
    path.write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    page = path.with_suffix(".html")
    page.write_text(render_brief(record, day), encoding="utf-8", newline="\n")
    (out_dir / "index.html").write_text(render_index(out_dir), encoding="utf-8", newline="\n")
    event("brief_written", date=record.brief_date.isoformat(), warning=record.warning)
    return path


def live(
    brief_date: dt.date,
    out_dir: Path,
    *,
    no_model: bool,
    env: dict[str, str],
    paths: dict[str, Path] | None = None,
    live_root: Path = LIVE,
) -> Path:
    """Snapshot the sister databases (read-only) into a day folder, then build its brief (D-038)."""
    day_dir = live_root / brief_date.isoformat()
    for name in ("citedesk.json", "citebook.json", "citetally.json", CSV_NAME):
        (day_dir / name).unlink(missing_ok=True)  # a failed source reads as missing, not stale
    at = dt.datetime.now(dt.UTC).replace(microsecond=0)
    day_dir.mkdir(parents=True, exist_ok=True)
    for source in snapshot(paths or DEFAULTS, day_dir, at):
        event("snapshot_failed", name=source)
    return build(day_dir, out_dir, no_model=no_model, env=env)


def evaluate(set_dir: Path, name: str, *, passes: int, no_model: bool, env: dict[str, str]) -> Path:
    """Build every day of a set `passes` times into eval/runs/, score it, write the report."""
    days = sorted(d for d in set_dir.iterdir() if d.is_dir())
    scores = []
    for n in range(1, passes + 1):
        out = Path("eval/runs") / name / f"pass-{n}"
        for day_dir in days:
            path = build(day_dir, out, no_model=no_model, env=env)
            record = BriefRecord.model_validate_json(path.read_text(encoding="utf-8"))
            scores.append(score_day(day_dir, record))
    model_settings = ModelSettings.from_env(env)
    header = [
        ("Set", f"`{set_dir.as_posix()}` ({len(days)} days), SHA-256 `{hash_set(set_dir)}`"),
        ("Passes", str(passes)),
        (
            "Model",
            "none (template text)"
            if no_model
            else f"{model_settings.provider} `{model_settings.model}`",
        ),
        ("Prompt version", PROMPT_VERSION),
        ("Run date", dt.date.today().isoformat()),
    ]
    report = Path("eval/reports") / f"{name}.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    text = report_markdown(f"Evaluation: {name}", header, scores)
    report.write_text(text, encoding="utf-8", newline="\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="citebrief")
    commands = parser.add_subparsers(dest="command", required=True)
    build_cmd = commands.add_parser("build", help="build one brief")
    build_cmd.add_argument("--day", type=Path, required=True)
    build_cmd.add_argument("--out", type=Path, default=Path("out/briefs"))
    build_cmd.add_argument("--no-model", action="store_true")
    live_cmd = commands.add_parser("live", help="snapshot the sister apps, then build the brief")
    live_cmd.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    live_cmd.add_argument("--out", type=Path, default=Path("out/briefs"))
    live_cmd.add_argument("--no-model", action="store_true")
    for source, default in DEFAULTS.items():
        live_cmd.add_argument(f"--{source}", type=Path, default=default, metavar="PATH")
    eval_cmd = commands.add_parser("eval", help="build, score, and report a whole set")
    eval_cmd.add_argument("--set", type=Path, required=True, dest="set_dir")
    eval_cmd.add_argument("--name", required=True, help="the run and report name")
    eval_cmd.add_argument("--passes", type=int, default=1)
    eval_cmd.add_argument("--no-model", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO, stream=sys.stderr, format="%(asctime)s %(levelname)s %(message)s"
    )
    try:
        if args.command == "eval":
            report = evaluate(
                args.set_dir, args.name, passes=args.passes, no_model=args.no_model, env=load_env()
            )
            print(report)
            return 0
        if args.command == "live":
            paths = {s: getattr(args, s) for s in DEFAULTS}
            print(live(args.date, args.out, no_model=args.no_model, env=load_env(), paths=paths))
            return 0
        path = build(args.day, args.out, no_model=args.no_model, env=load_env())
    except ConfigError as exc:
        print(f"CONFIG_ERROR: {exc}", file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
