#!/usr/bin/env python3
import csv
import sys
from pathlib import Path


def read_ids(path: Path, key: str):
    ids = set()
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            value = (row.get(key) or "").strip()
            if value:
                ids.add(value)
    return ids


def main() -> int:
    if len(sys.argv) != 5:
        print("Usage: audit_asset_coverage.py <storyboard.csv> <storyboard_id_col> <asset_manifest.csv> <asset_id_col>")
        return 1
    storyboard = Path(sys.argv[1])
    s_col = sys.argv[2]
    assets = Path(sys.argv[3])
    a_col = sys.argv[4]
    if not storyboard.exists() or not assets.exists():
        print("Missing storyboard or asset manifest")
        return 1
    required_ids = read_ids(storyboard, s_col)
    asset_ids = read_ids(assets, a_col)
    missing = sorted(required_ids - asset_ids)
    extra = sorted(asset_ids - required_ids)
    print("Missing:", ", ".join(missing) if missing else "none")
    print("Extra:", ", ".join(extra) if extra else "none")
    return 0 if not missing else 2


if __name__ == "__main__":
    raise SystemExit(main())
