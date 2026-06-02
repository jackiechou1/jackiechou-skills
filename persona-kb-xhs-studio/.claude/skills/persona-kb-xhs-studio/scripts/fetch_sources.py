#!/usr/bin/env python3
"""Fetch URLs or local files into persona raw storage."""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import shutil
from pathlib import Path
from urllib.parse import urlparse

import requests


def safe_name(value: str) -> str:
    h = hashlib.sha1(value.encode("utf-8")).hexdigest()[:10]
    return h


def fetch_url(url: str, dest_dir: Path) -> Path:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    suffix = ".html"
    content_type = response.headers.get("content-type", "")
    if "pdf" in content_type:
        suffix = ".pdf"
    name = safe_name(url) + suffix
    path = dest_dir / name
    path.write_bytes(response.content)
    meta = {
        "type": "url",
        "url": url,
        "status": response.status_code,
        "content_type": content_type,
        "saved_as": path.name,
    }
    (dest_dir / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def copy_local(source: Path, dest_dir: Path) -> Path:
    suffix = source.suffix or mimetypes.guess_extension(mimetypes.guess_type(str(source))[0] or "") or ".bin"
    name = safe_name(str(source.resolve())) + suffix
    path = dest_dir / name
    shutil.copy2(source, path)
    meta = {
        "type": "file",
        "source": str(source),
        "saved_as": path.name,
    }
    (dest_dir / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("target")
    parser.add_argument("inputs", nargs="+")
    args = parser.parse_args()

    raw_dir = Path(args.target)
    raw_dir.mkdir(parents=True, exist_ok=True)

    for item in args.inputs:
        if urlparse(item).scheme in {"http", "https"}:
            path = fetch_url(item, raw_dir)
        else:
            path = copy_local(Path(item), raw_dir)
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
