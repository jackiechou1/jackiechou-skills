#!/usr/bin/env python3
import re
import sys
from pathlib import Path


def split_sentences(text: str):
    parts = re.split(r'(?<=[。！？!?])\s*', text)
    return [p.strip() for p in parts if p.strip()]


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: build_tts_chunks.py <script.md> <output.md>")
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.exists():
        print(f"Missing script: {src}")
        return 1
    text = src.read_text(encoding="utf-8")
    lines = []
    sentences = split_sentences(text)
    if not sentences:
        print("No sentences found")
        return 1
    for idx, sentence in enumerate(sentences, start=1):
        chunk_id = f"V{idx:02d}"
        est = max(1.5, len(sentence) / 5.5)
        lines.append(
            f"## Chunk {chunk_id}\n"
            f"- linked shots: [fill]\n"
            f"- text: {sentence}\n"
            f"- estimated duration: {est:.1f}s\n"
            f"- pause notes: normal\n"
            f"- emphasis notes: [fill if needed]\n"
            f"- pronunciation notes: [none]\n"
            f"- retry simplification: shorten sentence if it sounds rushed\n"
        )
    dst.write_text("# TTS Script\n\n" + "\n".join(lines), encoding="utf-8")
    print(f"Wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
