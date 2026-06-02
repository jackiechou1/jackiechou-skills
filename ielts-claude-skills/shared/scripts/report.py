#!/usr/bin/env python3
import argparse

from lib.paths import store_dir
from lib.profile_store import load_profile
from lib.reporter import dashboard, summary, weekly
from lib.store import read_jsonl


def main():
    parser = argparse.ArgumentParser(description="Generate IELTS text reports.")
    parser.add_argument("--store-dir")
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("summary")
    s.add_argument("--last", type=int, default=200)
    sub.add_parser("weekly")
    sub.add_parser("dashboard")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    events = read_jsonl(path / "events.jsonl")
    profile = load_profile(path)
    if args.cmd == "summary":
        print(summary(events, limit=args.last))
    elif args.cmd == "weekly":
        print(weekly(events, profile))
    else:
        print(dashboard(events, profile))


if __name__ == "__main__":
    main()
