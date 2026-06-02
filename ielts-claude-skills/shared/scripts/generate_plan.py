#!/usr/bin/env python3
"""Backward-compatible wrapper for v3.1 users. Prefer plan.py."""
import argparse

from lib.paths import store_dir
from lib.profile_store import load_profile
from lib.store import read_jsonl
from lib.planner import today_plan


def main():
    parser = argparse.ArgumentParser(description="Generate today's IELTS plan. Prefer plan.py today.")
    parser.add_argument("--store-dir")
    parser.add_argument("--minutes", type=int, default=90)
    parser.add_argument("--max-tasks", type=int, default=3)
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    print(today_plan(read_jsonl(path / "events.jsonl"), load_profile(path), minutes=args.minutes, max_tasks=args.max_tasks))


if __name__ == "__main__":
    main()
