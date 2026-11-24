"""Print the SHA-256 of an evaluation set (TRD Section 12).

The hash covers each file's relative path and bytes, in sorted path order, with CRLF changed to LF,
so the same set gives the same hash on Windows and on Linux. The sealed set's hash is committed
before its one run; a different hash at run time means the set changed.

Usage: python -m tools.hash_set <set folder>
"""

import hashlib
import sys
from pathlib import Path


def hash_set(folder: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        relative = path.relative_to(folder).as_posix()
        digest.update(relative.encode("utf-8") + b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print("usage: python -m tools.hash_set <set folder>", file=sys.stderr)
        return 2
    print(hash_set(Path(argv[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
