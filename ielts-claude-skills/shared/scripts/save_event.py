#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

from lib.events import normalize_event
from lib.paths import store_dir
from lib.store import append_jsonl, init_store


def load_event(args):
    if args.event_json:
        return json.loads(args.event_json)
    if args.event_file:
        return json.loads(Path(args.event_file).read_text(encoding="utf-8-sig"))
    raw = sys.stdin.read().strip()
    if not raw:
        raise ValueError("No event JSON supplied. Use --event-json, --event-file, or stdin.")
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description="Validate and append an IELTS_EVENT v4.1 to events.jsonl.")
    parser.add_argument("--store-dir")
    parser.add_argument("--event-json")
    parser.add_argument("--event-file")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    init_store(path)
    event = normalize_event(load_event(args))
    append_jsonl(path / "events.jsonl", event)
    print(f"Saved IELTS_EVENT v{event['schema_version']} to {path / 'events.jsonl'}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
