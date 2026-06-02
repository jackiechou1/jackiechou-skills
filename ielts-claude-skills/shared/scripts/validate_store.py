#!/usr/bin/env python3
import argparse
import json
import sys

from lib.events import normalize_event
from lib.paths import store_dir
from lib.profile_store import load_profile
from lib.schema import validate_event, validate_profile


def main():
    parser = argparse.ArgumentParser(description="Validate IELTS profile and events store.")
    parser.add_argument("--store-dir")
    parser.add_argument("--strict", action="store_true", help="Require v4.1 events without compatibility normalization.")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    errors = []
    profile = load_profile(path)
    if profile is None:
        errors.append("profile.json is missing")
    else:
        errors.extend(f"profile: {e}" for e in validate_profile(profile))
    events_path = path / "events.jsonl"
    if not events_path.exists():
        errors.append("events.jsonl is missing")
    else:
        for line_no, line in enumerate(events_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                if args.strict:
                    event_errors = validate_event(event)
                else:
                    event_errors = validate_event(normalize_event(event))
                errors.extend(f"events.jsonl:{line_no}: {e}" for e in event_errors)
            except Exception as exc:
                errors.append(f"events.jsonl:{line_no}: {exc}")
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("VALID")
    print(f"store_dir: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
