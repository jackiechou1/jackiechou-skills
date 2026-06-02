#!/usr/bin/env python3
import csv
import sys
from collections import defaultdict
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: build_retry_plan.py <retry_log.csv> <output.md>")
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.exists():
        print(f"Missing retry log: {src}")
        return 1
    groups = defaultdict(list)
    with src.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row.get("retry_priority") or "p2").strip().lower()
            groups[key].append(row)
    lines = ["# Retry Plan", ""]
    for priority in ["p0", "p1", "p2"]:
        lines.append(f"## {priority.upper()}")
        items = groups.get(priority, [])
        if not items:
            lines.append("- none")
            lines.append("")
            continue
        for row in items:
            shot = row.get("shot_id") or "[shot]"
            summary = row.get("issue_summary") or "issue"
            action = row.get("recommended_action") or "retry"
            lines.append(f"- {shot}: {summary} -> {action}")
        lines.append("")
    dst.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
