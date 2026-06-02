#!/usr/bin/env python3
"""Create starter KB markdown files from normalized text.

This is a structuring helper, not the final intelligence layer.
Claude Code should usually refine the outputs after this script runs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SECTIONS = {
    "timeline.md": "# Timeline\n\n- Add major life and career turns here.\n",
    "beliefs.md": "# Beliefs\n\n- Add repeated worldview claims here.\n",
    "frameworks.md": "# Frameworks\n\n- Add repeatable models, methods, and checklists here.\n",
    "quotes.md": "# Quotes\n\n- Add direct quotes and recurring phrases here.\n",
    "topics.md": "# Topics\n\n- Add the person's dominant topic clusters here.\n",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("normalized_dir")
    parser.add_argument("kb_dir")
    args = parser.parse_args()

    normalized_dir = Path(args.normalized_dir)
    kb_dir = Path(args.kb_dir)
    kb_dir.mkdir(parents=True, exist_ok=True)

    texts = []
    for path in sorted(normalized_dir.glob("*.txt")):
        texts.append({"file": path.name, "preview": path.read_text(encoding="utf-8", errors="ignore")[:400]})

    for name, content in SECTIONS.items():
        target = kb_dir / name
        if not target.exists():
            target.write_text(content, encoding="utf-8")

    source_index = {
        "normalized_files": [t["file"] for t in texts],
        "previews": texts,
    }
    (kb_dir / "source_index.json").write_text(json.dumps(source_index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote KB scaffold in {kb_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
