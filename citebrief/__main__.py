"""Command line (TRD Section 7): `python -m citebrief build --day <day folder> [--no-model]`.

The day folder name is the brief date, as in eval/sets/dev/2026-12-01. The provider comes from
CITEBRIEF_MODEL_PROVIDER (one setting, E5). The JSON record goes to out/briefs/<date>.json.
"""

import argparse
import datetime as dt
import sys
from pathlib import Path

from citebrief.compute import compute_day
from citebrief.config import ConfigError, ModelSettings, Settings, load_env
from citebrief.pipeline import Outcome, write_checked
from citebrief.providers import build_provider
from citebrief.record import build_record
from citebrief.template import item_sentence


def build(day_dir: Path, out_dir: Path, *, no_model: bool, env: dict[str, str]) -> Path:
    settings = Settings.from_env(env)
    model_settings = ModelSettings.from_env(env)
    day = compute_day(day_dir, dt.date.fromisoformat(day_dir.name), settings)
    ranked = day.ranking.act_today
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
    path.write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="citebrief")
    commands = parser.add_subparsers(dest="command", required=True)
    build_cmd = commands.add_parser("build", help="build one brief")
    build_cmd.add_argument("--day", type=Path, required=True)
    build_cmd.add_argument("--out", type=Path, default=Path("out/briefs"))
    build_cmd.add_argument("--no-model", action="store_true")
    args = parser.parse_args(argv)
    try:
        path = build(args.day, args.out, no_model=args.no_model, env=load_env())
    except ConfigError as exc:
        print(f"CONFIG_ERROR: {exc}", file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
