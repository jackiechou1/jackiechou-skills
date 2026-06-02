#!/usr/bin/env python3
"""Create a starter card-script outline from an article."""
from __future__ import annotations

import argparse
from pathlib import Path

TEMPLATE = """# Card Script

## Page 1
- role: hook
- title: 
- key_point: 
- support: 

## Page 2
- role: tension
- title: 
- key_point: 
- support: 

## Page 3
- role: framework
- title: 
- key_point: 
- support: 

## Page 4
- role: proof
- title: 
- key_point: 
- support: 

## Page 5
- role: CTA
- title: 
- key_point: 
- support: 
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("article")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    article_path = Path(args.article)
    article = article_path.read_text(encoding="utf-8", errors="ignore")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(TEMPLATE + "\n\n<!-- Article preview -->\n\n" + article[:1200], encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
