#!/usr/bin/env python3
"""
generate_writing.py -- IELTS Writing practice format converter.

Converts a Markdown writing practice file into PDF, LaTeX, and/or Word formats.
Reuses the same conversion engine as generate_reading.py.

Usage:
    python generate_writing.py INPUT_MD [--formats md pdf latex word] [--output-dir DIR]
"""

import sys
from pathlib import Path

# Reuse conversion functions from generate_reading
_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
from generate_reading import md_to_pdf, md_to_latex, md_to_word, AVAILABLE_FORMATS

import argparse
import shutil


def main():
    parser = argparse.ArgumentParser(
        description="Convert IELTS Writing Markdown to PDF / LaTeX / Word."
    )
    parser.add_argument("input_md", help="Path to the source Markdown file.")
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["md", "pdf", "latex", "word"],
        choices=sorted(AVAILABLE_FORMATS),
        help="Output formats (default: all).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory. Defaults to same directory as input.",
    )
    args = parser.parse_args()

    md_path = Path(args.input_md).resolve()
    if not md_path.exists():
        print(f"ERROR: {md_path} not found.", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.output_dir).resolve() if args.output_dir else md_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    stem = md_path.stem
    formats = set(args.formats)

    print(f"Source:  {md_path}")
    print(f"Output:  {out_dir}")
    print(f"Formats: {', '.join(sorted(formats))}")
    print()

    if "md" in formats:
        target_md = out_dir / md_path.name
        if target_md != md_path:
            shutil.copy2(md_path, target_md)
            print(f"  MD   -> {target_md}")
        else:
            print(f"  MD   -> {target_md} (source)")

    if "pdf" in formats:
        md_to_pdf(md_path, out_dir / f"{stem}.pdf")

    if "latex" in formats:
        md_to_latex(md_path, out_dir / f"{stem}.tex")

    if "word" in formats:
        md_to_word(md_path, out_dir / f"{stem}.docx")

    print("\nDone.")


if __name__ == "__main__":
    main()
