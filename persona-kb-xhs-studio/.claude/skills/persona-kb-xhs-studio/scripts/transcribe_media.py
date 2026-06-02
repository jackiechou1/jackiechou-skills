#!/usr/bin/env python3
"""Transcribe media files using whisper if available.

Expected workflow:
1. use yt-dlp externally or in Claude Code to download media
2. call this script on the local audio/video file
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("media")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    media = Path(args.media)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    whisper = shutil.which("whisper")
    if whisper is None:
        out.write_text(
            "Whisper CLI not found. Install openai-whisper and rerun.\n",
            encoding="utf-8",
        )
        print(f"wrote placeholder {out}")
        return 0

    cmd = [whisper, str(media), "--task", "transcribe", "--output_format", "txt", "--output_dir", str(out.parent)]
    subprocess.run(cmd, check=True)
    generated = out.parent / f"{media.stem}.txt"
    if generated.exists() and generated != out:
        generated.replace(out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
