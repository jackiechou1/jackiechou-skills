#!/usr/bin/env python3
import sys
from pathlib import Path

DEFAULT = {
    "realistic": "flicker, unstable identity, plastic skin, wrong anatomy, floating objects, extra limbs, unreadable face, wrong era props",
    "ui": "crooked text, unreadable interface, warped buttons, duplicate panels, broken alignment",
    "battle": "rubber weapons, floating horses, impossible armor, cartoon blood, inconsistent dust direction",
}


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: build_negative_prompts.py <profile> <output.txt>")
        return 1
    profile = sys.argv[1].strip().lower()
    output = Path(sys.argv[2])
    output.write_text(DEFAULT.get(profile, DEFAULT["realistic"]), encoding="utf-8")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
