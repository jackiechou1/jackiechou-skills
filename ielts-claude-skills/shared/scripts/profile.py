#!/usr/bin/env python3
import argparse
import json
import sys

from lib.paths import store_dir
from lib.profile_store import init_profile, load_profile, update_profile
from lib.schema import validate_profile
from lib.store import init_store


def parse_updates(args):
    mapping = {
        "exam_type": "exam_type",
        "exam_date": "exam_date",
        "weekly_hours": "weekly_hours",
        "language": "language",
        "target_overall": "target.overall",
        "target_listening": "target.listening",
        "target_reading": "target.reading",
        "target_writing": "target.writing",
        "target_speaking": "target.speaking",
        "current_listening": "current.listening",
        "current_reading": "current.reading",
        "current_writing": "current.writing",
        "current_speaking": "current.speaking"
    }
    updates = {}
    for attr, key in mapping.items():
        value = getattr(args, attr, None)
        if value is not None:
            updates[key] = value
    return updates


def main():
    parser = argparse.ArgumentParser(description="Manage IELTS learner profile.")
    parser.add_argument("--store-dir")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("show")
    up = sub.add_parser("update")
    up.add_argument("--exam-type", choices=["academic", "general", "unknown"])
    up.add_argument("--exam-date")
    up.add_argument("--weekly-hours", type=float)
    up.add_argument("--language")
    for name in ("overall", "listening", "reading", "writing", "speaking"):
        up.add_argument(f"--target-{name}", type=float, dest=f"target_{name}")
    for name in ("listening", "reading", "writing", "speaking"):
        up.add_argument(f"--current-{name}", type=float, dest=f"current_{name}")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    init_store(path)
    if args.cmd == "init":
        profile = init_profile(path)
    elif args.cmd == "show":
        profile = load_profile(path) or init_profile(path)
    else:
        profile = update_profile(path, parse_updates(args))
    errors = validate_profile(profile)
    if errors:
        raise ValueError("; ".join(errors))
    print(json.dumps(profile, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
