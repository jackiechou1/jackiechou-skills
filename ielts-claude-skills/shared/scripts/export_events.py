#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from lib.events import get_error_tags, get_next_actions, score_signal
from lib.paths import store_dir
from lib.store import read_jsonl


def export_markdown(events):
    lines = ["# IELTS Events Export", ""]
    for i, event in enumerate(events, 1):
        lines.append(f"## {i}. {event.get('created_at', 'unknown')} - {event.get('module', 'unknown')}")
        lines.append(f"- event_type: {event.get('event_type', 'unknown')}")
        sig = score_signal(event)
        if sig:
            lines.append(f"- score: {sig}")
        tags = get_error_tags(event)
        if tags:
            lines.append(f"- tags: {', '.join(tags)}")
        actions = get_next_actions(event)
        if actions:
            lines.append("- next actions:")
            for action in actions:
                lines.append(f"  - {action}")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Export IELTS events as JSONL or Markdown.")
    parser.add_argument("--store-dir")
    parser.add_argument("--format", choices=["jsonl", "markdown"], default="markdown")
    parser.add_argument("--output")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    events = read_jsonl(path / "events.jsonl")
    if args.format == "jsonl":
        content = "".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in events)
    else:
        content = export_markdown(events)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
        print(f"Exported {len(events)} events to {out}")
    else:
        print(content)


if __name__ == "__main__":
    main()
