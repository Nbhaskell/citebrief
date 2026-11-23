"""Write fixtures/business/kestrel_hollow.json from the Citedesk business facts.

  python -m tools.extract_business [path/to/citedesk/universe/facts.json]

The time zone is not in facts.json; it comes from Citebook's business_tz setting (D-006).
"""

import json
import sys
from pathlib import Path
from typing import Any

from citebrief.contracts import BusinessCalendar

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FACTS = ROOT.parent / "citedesk" / "universe" / "facts.json"
OUT = ROOT / "fixtures" / "business" / "kestrel_hollow.json"


def calendar_from_facts(facts: dict[str, Any]) -> BusinessCalendar:
    office = facts["hours"]["office"]
    return BusinessCalendar.model_validate(
        {
            "time_zone": "America/Los_Angeles",
            "monday_to_friday": office["monday_to_friday"],
            "saturday": office["saturday"],
            "closed_dates": facts["hours"]["closed_dates"],
        },
        strict=False,  # facts.json holds times and dates as text
    )


def main(argv: list[str]) -> None:
    facts_path = Path(argv[0]) if argv else DEFAULT_FACTS
    calendar = calendar_from_facts(json.loads(facts_path.read_text(encoding="utf-8")))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(calendar.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
