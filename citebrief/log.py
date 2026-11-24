"""Structured log lines that hold IDs, codes, counts, and timings only (REQ-19, BRIEF-73).

Each line is `event=<name> key=value ...`. A string value must look like an ID or a code (letters,
digits, and `_ : . -`, at most 80 characters); any other string is written as REDACTED. So source
text, prompt text, and model text cannot reach a log line, even by a coding error.
"""

import logging
import re

LOGGER = logging.getLogger("citebrief")
SAFE = re.compile(r"[\w:.\-]{1,80}")

Value = str | int | bool | None


def safe(value: Value) -> str:
    if value is None or isinstance(value, bool | int):
        return str(value)
    return value if SAFE.fullmatch(value) else "REDACTED"


def event(event_name: str, /, **fields: Value) -> None:
    parts = [f"event={safe(event_name)}"] + [f"{k}={safe(v)}" for k, v in fields.items()]
    LOGGER.info(" ".join(parts))
