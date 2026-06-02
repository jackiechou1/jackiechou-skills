#!/usr/bin/env python3
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(ROOT))

from lib.events import normalize_event
from lib.paths import store_dir
from lib.store import append_jsonl, now_iso, read_jsonl


def main():
    parser = argparse.ArgumentParser(description="Migrate v3.1 IELTS events to v4.1.")
    parser.add_argument("--store-dir")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.dry_run and not args.apply:
        parser.error("Choose --dry-run or --apply")
    path = store_dir(args.store_dir)
    events_path = path / "events.jsonl"
    events = read_jsonl(events_path)
    migrated = [normalize_event(e) for e in events]
    changed = sum(1 for before, after in zip(events, migrated) if before != after)
    print(f"events: {len(events)}")
    print(f"would_migrate: {changed}")
    if args.dry_run:
        return
    backups = path / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    backup = backups / f"events.v3_1.backup.{now_iso().replace(':', '-')}.jsonl"
    if events_path.exists():
        shutil.copy2(events_path, backup)
    events_path.write_text("", encoding="utf-8")
    for event in migrated:
        append_jsonl(events_path, event)
    print(f"backup: {backup}")
    print(f"migrated: {events_path}")


if __name__ == "__main__":
    main()
