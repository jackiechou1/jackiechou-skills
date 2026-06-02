#!/usr/bin/env python3
"""Backward-compatible wrapper for v3.1 users. Prefer report.py summary."""
import argparse

from lib.paths import store_dir
from lib.reporter import summary
from lib.store import read_jsonl


def main():
    parser = argparse.ArgumentParser(description="Summarize IELTS_EVENT records. Prefer report.py summary.")
    parser.add_argument("--store-dir")
    parser.add_argument("--last", type=int, default=200)
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    print(summary(read_jsonl(path / "events.jsonl"), limit=args.last))


if __name__ == "__main__":
    main()
