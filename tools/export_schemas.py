"""Write schemas/*.schema.json from the contract models. A test fails if the files are stale.

python -m tools.export_schemas
"""

import json
from pathlib import Path

from pydantic import BaseModel

from citebrief.contracts import (
    AnswerKey,
    BusinessCalendar,
    CitebookFile,
    CitedeskFile,
    CitetallyFile,
)

SCHEMAS: dict[str, type[BaseModel]] = {
    "citedesk": CitedeskFile,
    "citebook": CitebookFile,
    "citetally": CitetallyFile,
    "business": BusinessCalendar,
    "answer_key": AnswerKey,
}
SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"


def render(model: type[BaseModel]) -> str:
    return json.dumps(model.model_json_schema(), indent=2, sort_keys=True) + "\n"


def main() -> None:
    SCHEMA_DIR.mkdir(exist_ok=True)
    for name, model in SCHEMAS.items():
        (SCHEMA_DIR / f"{name}.schema.json").write_text(
            render(model), encoding="utf-8", newline="\n"
        )
    print(f"Wrote {len(SCHEMAS)} schemas to {SCHEMA_DIR.name}/")


if __name__ == "__main__":
    main()
