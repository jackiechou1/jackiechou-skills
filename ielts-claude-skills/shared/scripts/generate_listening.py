#!/usr/bin/env python3
"""
generate_listening.py -- IELTS Listening practice format converter + multi-voice TTS.

Converts a Markdown listening practice file into PDF, LaTeX, Word, and generates
multi-voice TTS audio with narrator instructions and pauses.

Usage:
    python generate_listening.py INPUT.md --formats md pdf word --tts --output-dir DIR
    python generate_listening.py INPUT.md --tts --tts-mode dictation

Requires:
    - fpdf2         (pip install fpdf2)
    - pypandoc      (pip install pypandoc_binary)
    - edge-tts      (pip install edge-tts)
"""

import argparse
import asyncio
import io
import os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
from generate_reading import md_to_pdf, md_to_latex, md_to_word, AVAILABLE_FORMATS


# ---------------------------------------------------------------------------
# Voice configuration
# ---------------------------------------------------------------------------

VOICES = {
    "narrator": "en-GB-LibbyNeural",
    "speaker_a": "en-GB-SoniaNeural",   # Female British
    "speaker_b": "en-GB-RyanNeural",    # Male British
    "speaker_c": "en-AU-NatashaNeural", # Female Australian
    "speaker_d": "en-US-GuyNeural",     # Male American
    "lecturer": "en-GB-RyanNeural",     # Male British (formal)
}

# Mapping of common speaker labels to voice keys
SPEAKER_MAP = {
    "narrator": "narrator",
    "receptionist": "speaker_a",
    "customer": "speaker_b",
    "guide": "speaker_a",
    "speaker a": "speaker_a",
    "speaker b": "speaker_b",
    "speaker c": "speaker_c",
    "sarah": "speaker_a",
    "james": "speaker_b",
    "tutor": "speaker_c",
    "lecturer": "lecturer",
    "professor": "lecturer",
    "student a": "speaker_a",
    "student b": "speaker_b",
    "student c": "speaker_c",
}


# ---------------------------------------------------------------------------
# Transcript parsing
# ---------------------------------------------------------------------------

def extract_transcript(md_path: Path) -> list:
    """
    Extract speaker turns from the 'Full Transcript' section.
    Returns list of dicts: [{"speaker": "...", "text": "...", "pause": float}, ...]
    """
    text = md_path.read_text(encoding="utf-8")

    # Find the Full Transcript section
    match = re.search(
        r"##\s*Full Transcript.*?\n(.*?)(?=\n##\s|\Z)",
        text, re.DOTALL
    )
    if not match:
        return []

    transcript_text = match.group(1)
    turns = []

    # Match patterns like: **[Speaker]**: text  or  *(pause Xs)*
    lines = transcript_text.splitlines()
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Check for pause instruction
        pause_match = re.match(r"\*\(pause\s+(\d+)\s*seconds?\)\*", line, re.IGNORECASE)
        if pause_match:
            turns.append({"speaker": "__pause__", "text": "", "pause": int(pause_match.group(1))})
            continue

        # Check for speaker turn: **[Speaker]**: text
        speaker_match = re.match(r"\*\*\[(.+?)\]\*\*\s*:\s*(.+)", line)
        if speaker_match:
            speaker = speaker_match.group(1).strip().lower()
            utterance = speaker_match.group(2).strip()
            # Clean markdown from utterance
            utterance = re.sub(r"\*\*(.+?)\*\*", r"\1", utterance)
            utterance = re.sub(r"\[.*?\]", "", utterance)  # Remove annotation tags
            utterance = utterance.strip()
            if utterance:
                turns.append({"speaker": speaker, "text": utterance, "pause": 0})

    return turns


def get_voice_for_speaker(speaker: str) -> str:
    """Map speaker label to TTS voice."""
    speaker_lower = speaker.lower().strip()
    voice_key = SPEAKER_MAP.get(speaker_lower, "speaker_a")
    return VOICES[voice_key]


# ---------------------------------------------------------------------------
# Multi-voice TTS generation
# ---------------------------------------------------------------------------

async def synthesize_turn(text: str, voice: str, rate: str = "+0%") -> bytes:
    """Synthesize a single turn and return MP3 bytes."""
    import edge_tts

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])
    return buffer.getvalue()


def generate_silence_mp3(duration_seconds: float) -> bytes:
    """Generate silent MP3 frames (approximate)."""
    # Simple approach: use edge-tts with a period and very short text
    # Better approach for production: use pydub or ffmpeg
    # For now, use a minimal silent frame approach
    # Each MP3 frame at 128kbps is ~0.026s
    # A simpler method: just write empty bytes that most players handle as silence
    # We'll use a pragmatic approach with edge-tts speaking a pause marker
    return b""  # Will be handled by concatenation tool


async def generate_multi_voice_audio(turns: list, output_path: Path, rate: str = "+0%"):
    """Generate multi-voice audio by concatenating speaker turns."""
    try:
        import edge_tts
    except ImportError:
        print("  WARN: edge-tts not installed. Run: pip install edge-tts", file=sys.stderr)
        return False

    # We'll generate individual MP3 files and concatenate
    temp_dir = Path(tempfile.mkdtemp())
    segment_files = []

    for i, turn in enumerate(turns):
        if turn["speaker"] == "__pause__":
            # Generate silence using a whispered dot
            pause_file = temp_dir / f"segment_{i:04d}.mp3"
            # Use narrator voice saying "..." very quietly for pause effect
            pause_text = "..." if turn["pause"] <= 3 else "... ... ..."
            try:
                communicate = edge_tts.Communicate(
                    pause_text,
                    VOICES["narrator"],
                    rate="-50%",
                    volume="-100%"
                )
                await communicate.save(str(pause_file))
                segment_files.append(pause_file)
            except Exception:
                pass
            continue

        voice = get_voice_for_speaker(turn["speaker"])
        seg_file = temp_dir / f"segment_{i:04d}.mp3"

        try:
            communicate = edge_tts.Communicate(turn["text"], voice, rate=rate)
            await communicate.save(str(seg_file))
            segment_files.append(seg_file)
        except Exception as e:
            print(f"    WARN: Failed to synthesize turn {i}: {e}", file=sys.stderr)
            continue

    # Concatenate all MP3 segments (simple binary concatenation works for MP3)
    if segment_files:
        with open(output_path, "wb") as out_f:
            for seg_file in segment_files:
                if seg_file.exists():
                    out_f.write(seg_file.read_bytes())

    # Cleanup
    for f in temp_dir.iterdir():
        f.unlink()
    temp_dir.rmdir()

    return output_path.exists() and output_path.stat().st_size > 0


def generate_listening_tts(md_path: Path, stem: str, out_dir: Path):
    """Generate multi-voice listening audio."""
    turns = extract_transcript(md_path)
    if not turns:
        print("  WARN: No transcript found for TTS generation.", file=sys.stderr)
        return

    print(f"  TTS: Found {len(turns)} turns in transcript")

    # Normal speed
    normal_path = out_dir / f"{stem}.mp3"
    success = asyncio.run(generate_multi_voice_audio(turns, normal_path, rate="+0%"))
    if success:
        size_kb = normal_path.stat().st_size // 1024
        print(f"    normal -> {normal_path} ({size_kb} KB)")
    else:
        print("    normal -> FAILED")
        return

    # Slow speed (for intensive listening)
    slow_path = out_dir / f"{stem}_slow.mp3"
    success = asyncio.run(generate_multi_voice_audio(turns, slow_path, rate="-25%"))
    if success:
        size_kb = slow_path.stat().st_size // 1024
        print(f"    slow   -> {slow_path} ({size_kb} KB)")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Convert IELTS Listening Markdown to PDF/Word + multi-voice TTS."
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
        help="Generate multi-voice TTS audio.",
    )
    parser.add_argument(
        "--tts-mode",
        choices=["full", "dictation"],
        default="full",
        help="TTS mode: 'full' for multi-voice dialogue, 'dictation' for single voice.",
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
    if args.tts:
        print(f"TTS:     {args.tts_mode} mode")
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
        if args.tts_mode == "dictation":
            # For dictation, use single narrator voice with pauses
            from generate_speaking import extract_plain_text, generate_tts
            text = extract_plain_text(md_path)
            if text.strip():
                generate_tts(text, stem, out_dir, VOICES["narrator"])
        else:
            generate_listening_tts(md_path, stem, out_dir)

    print("\nDone.")


if __name__ == "__main__":
    main()
