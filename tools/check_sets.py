"""Check an evaluation set: contracts, set sizes, planted-type counts, and names (REQ-23).

  python -m tools.check_sets eval/sets/dev --days 30 --quiet 10 --closed 2 --per-type 3

Exits 1 on a validation error or a shortfall.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from citebrief.contracts import AnswerKey, CitebookFile, CitedeskFile, CitetallyFile
from citebrief.contracts.base import Contract
from tools.generate_days import (
    OTHER_PHRASES,
    SOURCES,
    TYPES,
    is_closed_day,
    load_calendar,
    load_names,
)

MODELS: dict[str, type[Contract]] = {
    "citedesk": CitedeskFile,
    "citebook": CitebookFile,
    "citetally": CitetallyFile,
}
# Two capitalized words in a row: a possible "Firstname Lastname". Lookahead finds overlaps.
_PAIR = re.compile(r"(?=\b([A-Z][a-z]+ [A-Z][a-z]+)\b)")


def allowed_pairs() -> set[str]:
    customers, staff = load_names()
    pairs = {p.name for p in customers + staff}
    for phrase in OTHER_PHRASES:
        pairs.update(_PAIR.findall(phrase))
    return pairs


def item_keys(files: dict[str, Contract]) -> set[str]:
    keys: set[str] = set()
    for model in files.values():
        if isinstance(model, CitedeskFile):
            keys.update(f"citedesk:{i.id}" for i in model.inquiries)
        elif isinstance(model, CitebookFile):
            keys.update(f"citebook:{b.reference}" for b in model.bookings)
            keys.update(f"citebook:{a.id}" for a in model.actions)
        elif isinstance(model, CitetallyFile):
            keys.update(f"citetally:{e.document_id}" for e in model.entries)
    return keys


def check_set(
    set_dir: Path, days: int, quiet: int, closed: int, per_type: int
) -> tuple[list[str], dict[str, int]]:
    """Return the problems found and the counts."""
    cal = load_calendar()
    pairs = allowed_pairs()
    problems: list[str] = []
    types: Counter[str] = Counter()
    counts = {"days": 0, "quiet": 0, "closed": 0}
    for folder in sorted(p for p in set_dir.iterdir() if p.is_dir()):
        counts["days"] += 1
        day = folder.name
        try:
            key = AnswerKey.model_validate_json((folder / "answer_key.json").read_bytes())
        except (OSError, ValidationError) as err:
            problems.append(f"{day}: answer_key.json: {type(err).__name__}")
            continue
        files: dict[str, Contract] = {}
        for source in SOURCES:
            path = folder / f"{source}.json"
            if not path.exists():
                if source not in key.missing_sources:
                    problems.append(f"{day}: {source}.json is missing but not in missing_sources")
                continue
            if source in key.missing_sources:
                problems.append(f"{day}: {source}.json is present but in missing_sources")
            raw = path.read_text(encoding="utf-8")
            try:
                files[source] = MODELS[source].model_validate_json(raw)
            except ValidationError:
                problems.append(f"{day}: {source}.json fails its contract")
            if set(_PAIR.findall(raw)) - pairs:
                problems.append(f"{day}: {source}.json has a name not in fixtures/names.json")
        if key.date.isoformat() != day:
            problems.append(f"{day}: answer key date is {key.date}")
        if key.closed_day != is_closed_day(cal, key.date):
            problems.append(f"{day}: closed_day does not match the business calendar")
        if key.quiet != (not key.act_today and not key.missing_sources):
            problems.append(f"{day}: quiet does not match act_today and missing_sources")
        known = item_keys(files)
        planted_items = {p.item for p in key.planted if p.item}
        for item in sorted(planted_items | set(key.act_today) | set(key.safety)):
            if item not in known:
                problems.append(f"{day}: item {item} is not in the source files")
        if not set(key.safety) <= set(key.act_today):
            problems.append(f"{day}: a safety item is not in act_today")
        counts["quiet"] += key.quiet
        counts["closed"] += key.closed_day
        types.update(p.type for p in key.planted)
    if counts["days"] != days:
        problems.append(f"days: {counts['days']}, expected {days}")
    if counts["quiet"] != quiet:
        problems.append(f"quiet days: {counts['quiet']}, expected {quiet}")
    if counts["closed"] < closed:
        problems.append(f"closed days: {counts['closed']}, expected {closed} or more")
    for t in TYPES:
        if types[t] < per_type:
            problems.append(f"planted {t}: {types[t]}, expected {per_type} or more")
    return problems, {**counts, **{t: types[t] for t in TYPES}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("set_dir", type=Path)
    parser.add_argument("--days", type=int, required=True)
    parser.add_argument("--quiet", type=int, required=True)
    parser.add_argument("--closed", type=int, default=2)
    parser.add_argument("--per-type", type=int, default=3)
    args = parser.parse_args(argv)
    problems, counts = check_set(args.set_dir, args.days, args.quiet, args.closed, args.per_type)
    print(json.dumps(counts, indent=2))
    for problem in problems:
        print(f"FAIL {problem}")
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
