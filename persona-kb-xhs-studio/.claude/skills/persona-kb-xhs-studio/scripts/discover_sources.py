#!/usr/bin/env python3
"""Discover likely source URLs for a target person.

This is intentionally lightweight: it creates a starter manifest that Claude Code
can enrich during an interactive session.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote_plus

SEARCH_TEMPLATES = [
    "https://www.google.com/search?q={query}",
    "https://www.youtube.com/results?search_query={query}",
]


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", value)
    return re.sub(r"-+", "-", value).strip("-") or "persona"


def build_queries(person: str) -> list[str]:
    base = [
        f'{person} official website',
        f'{person} blog newsletter',
        f'{person} podcast interview',
        f'{person} youtube',
    ]
    return base


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("person")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    person = args.person.strip()
    slug = slugify(person)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    queries = build_queries(person)
    payload = {
        "person": person,
        "slug": slug,
        "queries": queries,
        "starter_urls": [
            {"query": q, "url": tpl.format(query=quote_plus(q))}
            for q in queries
            for tpl in SEARCH_TEMPLATES
        ],
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
