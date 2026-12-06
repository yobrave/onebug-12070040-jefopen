"""One-Liner Open entry: audit one joke line and ship it to the output dir."""
import json
import os
import sys
from pathlib import Path

CAP = 280
NAME = "entry.txt"
AUDIT_TAG = "citation joke staged 2026-12-07"


def audit(line):
    problems = []
    bare = line.strip()
    if len(bare) == 0:
        problems.append("line is empty")
    if len(bare) > CAP:
        problems.append("line runs %d past cap %d" % (len(bare), CAP))
    return problems, len(bare)


def ship(line, root):
    root.mkdir(parents=True, exist_ok=True)
    mark = root / NAME
    mark.write_bytes(line.encode("utf-8"))
    return mark


def main():
    home = Path(__file__).resolve().parent
    origin = home / NAME
    if not origin.is_file():
        print(json.dumps({"verdict": "reject", "why": "origin missing"}))
        return 1
    line = origin.read_text(encoding="utf-8")
    problems, size = audit(line)
    if problems:
        print(json.dumps({"verdict": "reject", "why": " | ".join(problems)}))
        return 1
    root = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    mark = ship(line, root)
    if mark.read_bytes() != line.encode("utf-8"):
        print(json.dumps({"verdict": "reject", "why": "ship bytes differ"}))
        return 1
    print(json.dumps({
        "verdict": "accept",
        "tag": AUDIT_TAG,
        "size": size,
        "cap": CAP,
        "mark": str(mark),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
