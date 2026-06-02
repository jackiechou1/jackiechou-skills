#!/usr/bin/env python3
import argparse

from lib.paths import store_dir
from lib.profile_store import load_profile
from lib.store import read_jsonl
from lib.planner import today_plan, week_plan, gap_report


def main():
    parser = argparse.ArgumentParser(description="Generate target-driven IELTS plans.")
    parser.add_argument("--store-dir")
    sub = parser.add_subparsers(dest="cmd", required=True)
    today = sub.add_parser("today")
    today.add_argument("--minutes", type=int, default=90)
    today.add_argument("--max-tasks", type=int, default=3)
    week = sub.add_parser("week")
    week.add_argument("--hours", type=float, default=10)
    sub.add_parser("gap")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    events = read_jsonl(path / "events.jsonl")
    profile = load_profile(path)
    if args.cmd == "today":
        print(today_plan(events, profile, minutes=args.minutes, max_tasks=args.max_tasks))
    elif args.cmd == "week":
        print(week_plan(events, profile, hours=args.hours))
    else:
        print(gap_report(profile))


if __name__ == "__main__":
    main()
