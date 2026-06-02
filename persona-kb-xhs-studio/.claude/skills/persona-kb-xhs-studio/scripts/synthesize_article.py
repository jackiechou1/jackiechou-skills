#!/usr/bin/env python3
"""Build a structured synthesis brief from a persona KB for Claude Code to expand."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_or_blank(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("kb_dir")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    kb_dir = Path(args.kb_dir)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "topic": args.topic,
        "beliefs": read_or_blank(kb_dir / "beliefs.md"),
        "frameworks": read_or_blank(kb_dir / "frameworks.md"),
        "quotes": read_or_blank(kb_dir / "quotes.md"),
        "topics": read_or_blank(kb_dir / "topics.md"),
        "timeline": read_or_blank(kb_dir / "timeline.md"),
        "instruction": "Use this brief to write a Chinese high-conviction article that preserves the person's thinking framework without sounding like a translation.",
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
