#!/usr/bin/env python3
"""
generate_speaking.py -- Speaking practice format converter + TTS generator.

Converts a Markdown speaking practice file into PDF, LaTeX, Word, and optionally
generates TTS audio at multiple speeds.

Usage:
    python generate_speaking.py INPUT.md --formats md pdf latex word --tts --output-dir DIR
    python generate_speaking.py INPUT.md --formats pdf --tts --voice en-GB-SoniaNeural

Requires:
    - fpdf2         (pip install fpdf2)         for PDF
    - pypandoc      (pip install pypandoc_binary) for Word
    - edge-tts      (pip install edge-tts)      for TTS (free, default)
"""

import argparse
import asyncio
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
from generate_reading import md_to_pdf, md_to_latex, md_to_word, AVAILABLE_FORMATS


# ---------------------------------------------------------------------------
# TTS Generation (Edge TTS -- free, high quality)
# ---------------------------------------------------------------------------

VOICE_PRESETS = {
    "british-female": "en-GB-SoniaNeural",
    "british-male": "en-GB-RyanNeural",
    "american-female": "en-US-JennyNeural",
    "american-male": "en-US-GuyNeural",
}

DEFAULT_VOICE = "en-GB-SoniaNeural"


def extract_plain_text(md_path: Path) -> str:
    """Extract readable plain text from annotated markdown for TTS."""
    text = md_path.read_text(encoding="utf-8")

    # Only extract the "Full Text" section if present
    match = re.search(
        r"##\s*Full Text.*?\n(.*?)(?=\n##\s|\n---\s*\n##|\Z)",
        text, re.DOTALL
    )
    if match:
        body = match.group(1)
    else:
        # Fallback: use everything between first --- and second ---
        parts = text.split("---")
        body = parts[2] if len(parts) > 2 else parts[0]

    # Remove markdown annotations
    body = re.sub(r"\*\*(.+?)\*\*", r"\1", body)  # bold
    body = re.sub(r"\*(.+?)\*", r"\1", body)       # italic
    body = re.sub(r"#{1,6}\s+", "", body)           # headings
    body = re.sub(r"\|.*?\|", "", body)             # tables
    body = re.sub(r"[/]{1,2}", " ", body)           # pause markers
    body = re.sub(r"[↗↘]", "", body)                # intonation arrows
    body = re.sub(r"\u203F", " ", body)             # ‿ linking symbol
    body = re.sub(r"\[weak:.*?\]", "", body)        # weak form notations
    body = re.sub(r"[●○]", "", body)                # rhythm dots
    body = re.sub(r"\n{3,}", "\n\n", body)          # excess newlines
    body = re.sub(r"^\s*[-*]\s+", "", body, flags=re.MULTILINE)  # list markers

    # Clean up
    lines = [l.strip() for l in body.splitlines() if l.strip() and len(l.strip()) > 10]
    return "\n".join(lines)


async def generate_tts_edge(text: str, output_path: Path, voice: str, rate: str = "+0%") -> bool:
    """Generate TTS audio using edge-tts."""
    try:
        import edge_tts
    except ImportError:
        print("  WARN: edge-tts not installed. Run: pip install edge-tts", file=sys.stderr)
        return False

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(output_path))
    return True


def generate_tts(text: str, stem: str, out_dir: Path, voice: str) -> None:
    """Generate TTS audio at three speeds."""
    speeds = [
        ("slow", "-30%", f"{stem}_slow.mp3"),
        ("normal", "+0%", f"{stem}.mp3"),
        ("fast", "+20%", f"{stem}_fast.mp3"),
    ]

    print("  TTS generation:")
    for label, rate, filename in speeds:
        output_path = out_dir / filename
        try:
            success = asyncio.run(generate_tts_edge(text, output_path, voice, rate))
            if success:
                size_kb = output_path.stat().st_size // 1024
                print(f"    {label:6s} -> {output_path} ({size_kb} KB)")
            else:
                print(f"    {label:6s} -> SKIPPED (edge-tts not available)")
                break
        except Exception as e:
            print(f"    {label:6s} -> ERROR: {e}", file=sys.stderr)
            break


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Convert Speaking Practice Markdown to PDF/LaTeX/Word + TTS audio."
    )
    parser.add_argument("input_md", help="Path to the source Markdown file.")
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["md", "pdf"],
        choices=sorted(AVAILABLE_FORMATS),
        help="Output formats (default: md pdf).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory. Defaults to same directory as input.",
    )
    parser.add_argument(
        "--tts",
        action="store_true",
        help="Generate TTS audio (requires edge-tts).",
    )
    parser.add_argument(
        "--voice",
        default=DEFAULT_VOICE,
        help=f"TTS voice name (default: {DEFAULT_VOICE}). "
             f"Presets: {', '.join(VOICE_PRESETS.keys())}",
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

    # Resolve voice preset
    voice = VOICE_PRESETS.get(args.voice, args.voice)

    print(f"Source:  {md_path}")
    print(f"Output:  {out_dir}")
    print(f"Formats: {', '.join(sorted(formats))}")
    if args.tts:
        print(f"TTS:     {voice}")
    print()

    # Format conversion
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

    # TTS
    if args.tts:
        plain_text = extract_plain_text(md_path)
        if plain_text.strip():
            generate_tts(plain_text, stem, out_dir, voice)
        else:
            print("  WARN: No text extracted for TTS.", file=sys.stderr)

    print("\nDone.")


if __name__ == "__main__":
    main()
