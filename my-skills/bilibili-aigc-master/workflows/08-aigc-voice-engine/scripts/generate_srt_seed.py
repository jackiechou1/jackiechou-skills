#!/usr/bin/env python3
import csv
import sys
from pathlib import Path


def format_ts(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main() -> int:
    if len(sys.argv) != 4:
        print("Usage: generate_srt_seed.py <subtitle.csv> <text_column> <output.srt>")
        return 1
    src = Path(sys.argv[1])
    text_col = sys.argv[2]
    dst = Path(sys.argv[3])
    if not src.exists():
        print(f"Missing CSV: {src}")
        return 1
    current = 0.0
    entries = []
    with src.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        idx = 1
        for row in reader:
            text = (row.get(text_col) or "").strip()
            if not text:
                continue
            duration = float(row.get("duration") or row.get("duration_sec") or 2.0)
            start = current
            end = current + duration
            entries.append(f"{idx}\n{format_ts(start)} --> {format_ts(end)}\n{text}\n")
            current = end
            idx += 1
    dst.write_text("\n".join(entries), encoding="utf-8")
    print(f"Wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
