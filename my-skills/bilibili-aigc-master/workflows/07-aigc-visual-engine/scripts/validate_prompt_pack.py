#!/usr/bin/env python3
import re
import sys
from pathlib import Path

REQUIRED_LABELS = [
    "Purpose:",
    "Shot type:",
    "Subject and action:",
    "Environment:",
    "Camera and movement:",
    "Light and color:",
    "Texture and material:",
    "Style and references:",
    "Duration and format:",
]


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_prompt_pack.py <prompt_pack.md>")
        return 1
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"Missing file: {path}")
        return 1
    text = path.read_text(encoding="utf-8")
    shots = re.findall(r"^## Shot ", text, flags=re.MULTILINE)
    if not shots:
        print("No shot blocks found")
        return 1
    missing = [label for label in REQUIRED_LABELS if label not in text]
    if missing:
        print("Missing labels: " + ", ".join(missing))
        return 1
    print(f"Prompt pack valid with {len(shots)} shot blocks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
