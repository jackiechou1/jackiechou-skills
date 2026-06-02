#!/usr/bin/env python3
"""Cut final shot clips and thumbnails from analysis.json."""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional


def which(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise SystemExit(f"missing required tool: {name}")
    return found


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ffprobe_duration(video: Path) -> Optional[float]:
    p = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(video)
    ], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        return float((p.stdout or "").strip())
    except Exception:
        return None


def has_audio(video: Path) -> bool:
    p = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(video)
    ], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return bool((p.stdout or "").strip())


def safe_slug(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9._-]+", "-", s)
    return s.strip("-") or "shot"


def fmt(x: float) -> str:
    return f"{float(x):.2f}"


def cut_clip(video: Path, start: float, end: float, out: Path, audio: bool) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    duration = max(0.05, end - start)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{start:.3f}", "-i", str(video), "-t", f"{duration:.3f}",
        "-map", "0:v:0", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
    ]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(out)]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and out.exists() and out.stat().st_size > 0


def thumb(video: Path, timestamp: float, out: Path) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{timestamp:.3f}", "-i", str(video), "-frames:v", "1",
        "-vf", "scale='min(960,iw)':-2", "-q:v", "2", str(out),
    ]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and out.exists() and out.stat().st_size > 0


def main() -> int:
    ap = argparse.ArgumentParser(description="split a video into final shot clips")
    ap.add_argument("--video", required=True)
    ap.add_argument("--analysis-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--thumbnail-only", action="store_true", help="write thumbnails and index without encoding mp4 clips")
    args = ap.parse_args()

    which("ffmpeg")
    which("ffprobe")
    video = Path(args.video).expanduser().resolve()
    analysis_path = Path(args.analysis_json).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()
    thumb_dir = out_dir / "thumbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    thumb_dir.mkdir(parents=True, exist_ok=True)

    if not video.exists():
        raise SystemExit(f"video not found: {video}")
    data = load_json(analysis_path)
    duration = ffprobe_duration(video)
    audio = has_audio(video)

    rows: List[Dict[str, Any]] = []
    for shot in data.get("shots", []):
        sid = int(shot.get("id", len(rows) + 1))
        start = float(shot.get("start", 0.0))
        end = float(shot.get("end", start + 0.1))
        if duration is not None:
            start = max(0.0, min(start, max(duration - 0.05, 0.0)))
            end = max(start + 0.05, min(end, duration))
        if end <= start:
            print(f"skip invalid shot {sid}: end <= start")
            continue
        name = f"shot-{sid:03d}_{fmt(start)}-{fmt(end)}.mp4"
        clip_path = out_dir / name
        thumb_path = thumb_dir / f"shot-{sid:03d}_{fmt(start)}-{fmt(end)}.jpg"
        ok_clip = False
        if not args.thumbnail_only:
            ok_clip = cut_clip(video, start, end, clip_path, audio=audio)
        ok_thumb = thumb(video, start + (end - start) / 2, thumb_path)
        rows.append({
            "id": sid,
            "title": shot.get("title", ""),
            "start": fmt(start),
            "end": fmt(end),
            "clip": clip_path.as_posix() if ok_clip else "",
            "thumbnail": thumb_path.as_posix() if ok_thumb else "",
            "asset_ref": shot.get("asset_ref", ""),
        })

    with (out_dir / "clip-index.csv").open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["id", "title", "start", "end", "clip", "thumbnail", "asset_ref"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(json.dumps({"clips": len(rows), "clip_index": (out_dir / "clip-index.csv").as_posix(), "audio_detected": audio}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
