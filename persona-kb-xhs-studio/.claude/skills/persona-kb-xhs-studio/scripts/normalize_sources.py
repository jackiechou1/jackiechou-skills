#!/usr/bin/env python3
"""Normalize raw source files into plain text files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import trafilatura
from bs4 import BeautifulSoup
from docx import Document
from pypdf import PdfReader


def normalize_html(path: Path) -> str:
    text = trafilatura.extract(path.read_text(encoding="utf-8", errors="ignore"))
    if text:
        return text
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "lxml")
    return soup.get_text("\n")


def normalize_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages)


def normalize_docx(path: Path) -> str:
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


def normalize_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("raw_dir")
    parser.add_argument("normalized_dir")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    out_dir = Path(args.normalized_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    for path in sorted(raw_dir.iterdir()):
        if path.suffix == ".json":
            continue
        suffix = path.suffix.lower()
        if suffix in {".html", ".htm"}:
            text = normalize_html(path)
        elif suffix == ".pdf":
            text = normalize_pdf(path)
        elif suffix == ".docx":
            text = normalize_docx(path)
        else:
            text = normalize_text(path)
        out_path = out_dir / f"{path.stem}.txt"
        out_path.write_text(text.strip() + "\n", encoding="utf-8")
        manifest.append({"raw": path.name, "normalized": out_path.name})
        print(out_path)

    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
