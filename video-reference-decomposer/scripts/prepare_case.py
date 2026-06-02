#!/usr/bin/env python3
"""Prepare an adaptive reference-video decomposition project.

The script builds the deterministic part of the workflow: metadata, video
profile, sampled frames, contact sheets, scene-cut candidates, audio/SRT intake,
and an adaptive analysis template that ChatGPT can complete after visual review.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
WORK_DIR_NAME = "_work"
PROJECT_MARKERS = (
    "analysis",
    "report",
    "json",
    "01-analysis",
    "02-report",
    "analysis.json",
    "case_seed.json",
    "json/analysis.json",
    "json/case_seed.json",
)


def run(cmd: List[str], check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    kwargs: Dict[str, Any] = {"text": True}
    if capture:
        kwargs.update({"stdout": subprocess.PIPE, "stderr": subprocess.PIPE})
    p = subprocess.run(cmd, **kwargs)
    if check and p.returncode != 0:
        joined = " ".join(cmd)
        err = p.stderr if capture else ""
        raise RuntimeError(f"command failed ({p.returncode}): {joined}\n{err}")
    return p


def which(name: str) -> Optional[str]:
    return shutil.which(name)


def require_ffmpeg() -> None:
    missing = [x for x in ("ffmpeg", "ffprobe") if not which(x)]
    if missing:
        raise SystemExit("missing required tools: " + ", ".join(missing) + ". install ffmpeg/ffprobe first.")


def ffprobe_json(video: Path) -> Dict[str, Any]:
    p = run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-print_format", "json", str(video)
    ], capture=True)
    return json.loads(p.stdout or "{}")


def get_duration(meta: Dict[str, Any]) -> float:
    fmt = meta.get("format") or {}
    try:
        return float(fmt.get("duration") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def first_stream(meta: Dict[str, Any], kind: str) -> Dict[str, Any]:
    for s in meta.get("streams", []):
        if s.get("codec_type") == kind:
            return s
    return {}


def fmt_seconds(x: float) -> str:
    return f"{float(x):.2f}"


def clock(x: float) -> str:
    x = max(0.0, float(x))
    m, s = divmod(x, 60)
    h, m = divmod(int(m), 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:05.2f}"
    return f"{m:02d}:{s:05.2f}"


def sanitize_project_name(name: str) -> str:
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", str(name or "").strip())
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip(" .-_")
    return text or "video-case"


def is_project_dir(path: Path) -> bool:
    return any((path / marker).exists() for marker in PROJECT_MARKERS)


def is_output_root(path: Path) -> bool:
    if path.name.lower() == "output":
        return True
    if not path.exists() or not path.is_dir():
        return False
    for child in path.iterdir():
        if child.is_dir() and is_project_dir(child):
            return True
    return False


def unique_project_dir(parent: Path, preferred_name: str) -> Path:
    base = sanitize_project_name(preferred_name)
    candidate = parent / base
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        candidate = parent / f"{base}-{index:02d}"
        if not candidate.exists():
            return candidate
        index += 1


def resolve_project_dir(out_arg: str, video: Path, title: str) -> Path:
    requested = Path(out_arg).expanduser().resolve()
    if is_project_dir(requested):
        return requested
    if is_output_root(requested):
        return unique_project_dir(requested, title.strip() or video.stem)
    return requested


def ensure_dirs(project: Path) -> Dict[str, Path]:
    work = project
    dirs = {
        "work": work,
        "analysis": project / "analysis",
        "analysis_csv": project / "analysis" / "csv",
        "frames": project / "analysis" / "frames",
        "scene_frames": project / "analysis" / "scene-frames",
        "analysis_clips": project / "analysis" / "shots-frames",
        "contact_sheets": project / "analysis" / "contact-sheets",
        "report": project / "report",
        "report_html": project / "report" / "html",
        "report_md": project / "report" / "md",
        "report_json": project / "report" / "json",
        "json": project / "json",
        "asr": project / "analysis" / "asr",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def copy_or_link(src: Path, dst: Path, mode: str = "copy") -> Path:
    if src.resolve() == dst.resolve():
        return dst
    if dst.exists():
        return dst
    if mode == "symlink":
        dst.symlink_to(src.resolve())
    else:
        shutil.copy2(src, dst)
    return dst


def rel(path: Optional[Path], start: Path) -> str:
    if not path:
        return ""
    try:
        return path.resolve().relative_to(start.resolve()).as_posix()
    except Exception:
        return path.as_posix()


def aspect_profile(width: Any, height: Any) -> Dict[str, Any]:
    try:
        w = int(width)
        h = int(height)
    except Exception:
        return {"label": "unknown", "ratio": None, "orientation": "unknown"}
    if w <= 0 or h <= 0:
        return {"label": "unknown", "ratio": None, "orientation": "unknown"}
    ratio = w / h
    if ratio < 0.72:
        label = "vertical 9:16-ish"
        orientation = "vertical"
    elif ratio > 1.33:
        label = "horizontal 16:9-ish"
        orientation = "horizontal"
    elif 0.9 <= ratio <= 1.12:
        label = "square-ish"
        orientation = "square"
    else:
        label = "mixed/other aspect"
        orientation = "other"
    return {"label": label, "ratio": round(ratio, 3), "orientation": orientation, "width": w, "height": h}


def duration_bucket(duration: float) -> str:
    if duration <= 0:
        return "unknown"
    if duration <= 20:
        return "micro clip"
    if duration <= 60:
        return "short clip"
    if duration <= 180:
        return "standard short video"
    if duration <= 600:
        return "long short-form / medium video"
    return "long-form video"


def auto_sample_count(duration: float) -> int:
    if duration <= 0:
        return 24
    if duration <= 20:
        return 14
    if duration <= 60:
        return 24
    if duration <= 180:
        return 36
    if duration <= 600:
        return 48
    return 72


def target_shot_range(duration: float) -> str:
    if duration <= 0:
        return "adaptive"
    if duration <= 20:
        return "4-8 effective shots"
    if duration <= 60:
        return "6-14 effective shots"
    if duration <= 180:
        return "10-28 effective shots"
    return "chapter map plus representative shot theater unless granular analysis is requested"


def default_compression_targets(duration: float) -> List[str]:
    if duration <= 20:
        return ["source-length faithful cut", "8-12s ultra-short cut"]
    if duration <= 60:
        return ["source-length optimized cut", "15-30s compressed cut"]
    if duration <= 180:
        return ["45-60s complete cut", "24-30s compressed cut"]
    return ["60-90s chapter trailer", "30s highlight cut", "chapter-level outline"]


def extract_frame(video: Path, timestamp: float, out: Path, width: int = 960) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale='min({width},iw)':-2"
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{max(0.0, timestamp):.3f}", "-i", str(video),
        "-frames:v", "1", "-vf", vf, "-q:v", "2", str(out),
    ]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and out.exists() and out.stat().st_size > 0


def uniform_times(duration: float, count: int) -> List[float]:
    if duration <= 0 or count <= 0:
        return []
    if duration < 1:
        return [duration / 2]
    return [min(duration - 0.05, max(0.05, duration * (i + 0.5) / count)) for i in range(count)]


def dedupe_times(times: Iterable[Tuple[float, str]], tolerance: float = 0.35) -> List[Tuple[float, str]]:
    result: List[Tuple[float, str]] = []
    for t, kind in sorted(times, key=lambda x: x[0]):
        if not result or abs(t - result[-1][0]) > tolerance:
            result.append((t, kind))
        else:
            old_t, old_kind = result[-1]
            if kind.startswith("scene") and not old_kind.startswith("scene"):
                result[-1] = (t, kind)
    return result


def detect_scene_cuts(video: Path, duration: float, threshold: float, max_cuts: int = 120) -> List[float]:
    if duration <= 0:
        return []
    filt = f"select='gt(scene,{threshold})',showinfo"
    cmd = ["ffmpeg", "-hide_banner", "-i", str(video), "-vf", filt, "-an", "-f", "null", "-"]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode not in (0, 1):
        return []
    cuts: List[float] = []
    for line in (p.stderr or "").splitlines():
        marker = "pts_time:"
        if marker in line:
            tail = line.split(marker, 1)[1].split()[0]
            try:
                t = float(tail)
            except ValueError:
                continue
            if 0.2 < t < duration - 0.2:
                cuts.append(t)
            if len(cuts) >= max_cuts:
                break
    clean: List[float] = []
    min_gap = 0.6 if duration <= 60 else 1.0
    for t in sorted(cuts):
        if not clean or t - clean[-1] >= min_gap:
            clean.append(t)
    return clean[:max_cuts]


def write_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def make_contact_sheet(frame_rows: List[Dict[str, Any]], out: Path, thumb_w: int = 320, title: str = "frames") -> Optional[Path]:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return None
    if not frame_rows:
        return None
    images = []
    labels = []
    for r in frame_rows:
        p = Path(r.get("path") or "")
        if not p.exists():
            continue
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            continue
        ratio = thumb_w / max(1, im.width)
        thumb_h = max(1, int(im.height * ratio))
        im = im.resize((thumb_w, thumb_h))
        images.append(im)
        labels.append(f"F{int(r['id']):03d} {clock(float(r['timestamp']))} {r.get('kind','')}")
    if not images:
        return None
    cols = 3 if len(images) <= 12 else 4
    if len(images) > 48:
        cols = 5
    label_h = 36
    header_h = 44
    cell_w = thumb_w
    cell_h = max(im.height for im in images) + label_h
    rows = math.ceil(len(images) / cols)
    sheet = Image.new("RGB", (cols * cell_w, header_h + rows * cell_h), (246, 247, 248))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
    draw.rectangle([0, 0, cols * cell_w, header_h], fill=(28, 31, 36))
    draw.text((14, 14), title, fill=(255, 255, 255), font=font)
    for idx, im in enumerate(images):
        x = (idx % cols) * cell_w
        y = header_h + (idx // cols) * cell_h
        sheet.paste(im, (x, y))
        draw.rectangle([x, y + im.height, x + cell_w, y + cell_h], fill=(255, 255, 255))
        draw.text((x + 8, y + im.height + 9), labels[idx], fill=(38, 44, 52), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=92)
    return out


def build_draft_segments(duration: float, cuts: List[float], max_segments: int) -> List[Dict[str, Any]]:
    if duration <= 0:
        return []
    usable_cuts = [t for t in cuts if 0.2 < t < duration - 0.2]
    if 1 <= len(usable_cuts) <= max_segments - 1:
        points = [0.0] + sorted(usable_cuts) + [duration]
        source = "scene_candidate"
    else:
        n = min(max_segments, max(4, int(round(duration / 8))))
        if duration > 600:
            n = min(max_segments, max(12, int(round(duration / 45))))
        points = [duration * i / n for i in range(n)] + [duration]
        source = "uniform_candidate"
    rows = []
    for i in range(len(points) - 1):
        start = round(points[i], 2)
        end = round(points[i + 1], 2)
        if end - start < 0.35:
            continue
        rows.append({
            "id": len(rows) + 1,
            "start": start,
            "end": end,
            "duration": round(end - start, 2),
            "source": source,
            "note": "candidate only; merge/split by story, instruction, emotion, or production function",
        })
    return rows


def extract_audio(video: Path, out_wav: Path) -> bool:
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video),
        "-vn", "-ac", "1", "-ar", "16000", str(out_wav)
    ]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and out_wav.exists() and out_wav.stat().st_size > 0


def run_whisper(audio: Path, out_dir: Path, model: str) -> Dict[str, Any]:
    status: Dict[str, Any] = {"requested": True, "ok": False, "message": ""}
    whisper = which("whisper")
    if whisper:
        cmd = [whisper, str(audio), "--model", model, "--output_dir", str(out_dir), "--output_format", "all"]
    else:
        cmd = [sys.executable, "-m", "whisper", str(audio), "--model", model, "--output_dir", str(out_dir), "--output_format", "all"]
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    status["ok"] = p.returncode == 0
    status["message"] = ((p.stdout or "") + "\n" + (p.stderr or ""))[-1800:]
    return status


def copy_optional_file(src_text: str, dst_dir: Path) -> str:
    if not src_text:
        return ""
    src = Path(src_text).expanduser().resolve()
    if not src.exists():
        return ""
    dst = dst_dir / src.name
    shutil.copy2(src, dst)
    return dst.as_posix()


def safe_float(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def main() -> int:
    ap = argparse.ArgumentParser(description="prepare an adaptive video reference decomposition project")
    ap.add_argument("--video", required=True, help="input video path")
    ap.add_argument("--out", required=True, help="project directory or output root; passing an output root creates a new per-video subdirectory")
    ap.add_argument("--title", default="", help="case title")
    ap.add_argument("--source-platform", default="unknown")
    ap.add_argument("--sample-count", type=int, default=0, help="0 means auto based on duration")
    ap.add_argument("--scene-threshold", type=float, default=0.32)
    ap.add_argument("--max-scene-frames", type=int, default=60)
    ap.add_argument("--srt", default="", help="optional srt file")
    ap.add_argument("--transcript", default="", help="optional transcript md/txt file")
    ap.add_argument("--copy-mode", choices=["copy", "symlink"], default="copy")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--asr", choices=["none", "whisper"], default="none")
    ap.add_argument("--whisper-model", default="base")
    ap.add_argument("--theme", default="auto", help="preferred report theme")
    ap.add_argument("--language", default="auto", help="preferred output language")
    args = ap.parse_args()

    require_ffmpeg()
    video = Path(args.video).expanduser().resolve()
    if not video.exists():
        raise SystemExit(f"video not found: {video}")
    title = args.title.strip() or video.stem
    project = resolve_project_dir(args.out, video, title)
    project.mkdir(parents=True, exist_ok=True)
    dirs = ensure_dirs(project)
    # Do not create 00-input or copy the source video into the project by default.
    # input_video = copy_or_link(video, dirs["input"] / video.name, args.copy_mode)
    input_video = video

    meta = ffprobe_json(input_video)
    duration = get_duration(meta)
    vstream = first_stream(meta, "video")
    astream = first_stream(meta, "audio")
    width = vstream.get("width")
    height = vstream.get("height")
    aspect = aspect_profile(width, height)
    sample_count = args.sample_count if args.sample_count > 0 else auto_sample_count(duration)
    max_segments = 24 if duration <= 180 else 36 if duration <= 600 else 48

    cuts = detect_scene_cuts(input_video, duration, args.scene_threshold, max_cuts=args.max_scene_frames)
    sample_pairs: List[Tuple[float, str]] = [(t, "uniform") for t in uniform_times(duration, sample_count)]
    sample_pairs.extend((t, "scene") for t in cuts[:args.max_scene_frames])
    sample_pairs = dedupe_times(sample_pairs, tolerance=0.35)

    frame_rows: List[Dict[str, Any]] = []
    scene_frame_rows: List[Dict[str, Any]] = []
    for idx, (t, kind) in enumerate(sample_pairs, 1):
        fname = f"frame-{idx:03d}_{t:.2f}s.jpg"
        out = dirs["frames"] / fname
        ok = extract_frame(input_video, t, out)
        if ok:
            row = {
                "id": idx,
                "timestamp": fmt_seconds(t),
                "clock": clock(t),
                "kind": kind,
                "relative_path": rel(out, project),
                "path": out.as_posix(),
            }
            frame_rows.append(row)
            if kind.startswith("scene"):
                scene_frame_rows.append(row)

    # Also export a smaller scene-only sequence from exact cut moments for quick review.
    if cuts:
        for idx, t in enumerate(cuts[:args.max_scene_frames], 1):
            out = dirs["scene_frames"] / f"scene-{idx:03d}_{t:.2f}s.jpg"
            if extract_frame(input_video, min(duration - 0.05, t + 0.08), out):
                scene_frame_rows.append({
                    "id": idx,
                    "timestamp": fmt_seconds(t),
                    "clock": clock(t),
                    "kind": "scene_cut",
                    "relative_path": rel(out, project),
                    "path": out.as_posix(),
                })

    contact = make_contact_sheet(frame_rows, dirs["contact_sheets"] / "frame-contact-sheet.jpg", title="timeline + scene sample frames")
    scene_contact = make_contact_sheet(scene_frame_rows[:80], dirs["contact_sheets"] / "scene-contact-sheet.jpg", title="scene cut candidate frames") if scene_frame_rows else None

    scene_rows: List[Dict[str, Any]] = []
    points = [0.0] + sorted(cuts) + ([duration] if duration else [])
    for i in range(max(0, len(points) - 1)):
        scene_rows.append({
            "id": i + 1,
            "start": fmt_seconds(points[i]),
            "end": fmt_seconds(points[i + 1]),
            "duration": fmt_seconds(points[i + 1] - points[i]),
        })

    draft_segments = build_draft_segments(duration, cuts, max_segments=max_segments)

    copied_srt_abs = copy_optional_file(args.srt, dirs["asr"])
    copied_transcript_abs = copy_optional_file(args.transcript, dirs["asr"])
    copied_srt = rel(Path(copied_srt_abs), project) if copied_srt_abs else ""
    copied_transcript = rel(Path(copied_transcript_abs), project) if copied_transcript_abs else ""

    audio_path = ""
    asr_status: Dict[str, Any] = {"requested": args.asr, "ok": False, "message": "not requested"}
    if not args.no_audio and astream:
        wav = dirs["asr"] / "audio_16k_mono.wav"
        if extract_audio(input_video, wav):
            audio_path = rel(wav, project)
            if args.asr == "whisper":
                asr_status = run_whisper(wav, dirs["asr"], args.whisper_model)
    elif not astream:
        asr_status = {"requested": args.asr, "ok": False, "message": "no audio stream detected"}

    scene_density = round(len(cuts) / max(duration, 1.0) * 60.0, 2)
    video_profile = {
        "duration_bucket": duration_bucket(duration),
        "target_shot_range": target_shot_range(duration),
        "compression_targets": default_compression_targets(duration),
        "aspect": aspect,
        "has_audio": bool(astream),
        "scene_cut_count": len(cuts),
        "scene_cuts_per_minute": scene_density,
        "scene_density_hint": "fast-cut" if scene_density > 18 else "moderate-cut" if scene_density > 6 else "slow/continuous",
        "sample_count": sample_count,
        "analysis_advice": "Use scene cuts as clues only. Final shots should follow story, instruction, persuasion, emotion, or visual-function beats.",
    }

    meta_summary = {
        "title": title,
        "source_platform": args.source_platform,
        "source_video_original": video.as_posix(),
        "source_video_project": "",
        "duration": duration,
        "duration_display": f"{duration:.2f}s" if duration else "unknown",
        "video_stream": {
            "width": width,
            "height": height,
            "codec": vstream.get("codec_name"),
            "avg_frame_rate": vstream.get("avg_frame_rate"),
            "pix_fmt": vstream.get("pix_fmt"),
        },
        "audio_stream": {
            "codec": astream.get("codec_name"),
            "sample_rate": astream.get("sample_rate"),
            "channels": astream.get("channels"),
        } if astream else {},
        "video_profile": video_profile,
        "frame_contact_sheet": rel(contact, project) if contact else "",
        "scene_contact_sheet": rel(scene_contact, project) if scene_contact else "",
        "frame_index": rel(dirs["analysis_csv"] / "frame-index.csv", project),
        "scene_frame_index": rel(dirs["analysis_csv"] / "scene-frame-index.csv", project),
        "scene_cuts": rel(dirs["analysis_csv"] / "scene-cuts.csv", project),
        "draft_segments": rel(dirs["analysis_csv"] / "segments-draft.json", project),
        "srt": copied_srt,
        "transcript": copied_transcript,
        "audio": audio_path,
        "asr_status": asr_status,
        "preferred_theme": args.theme,
        "preferred_language": args.language,
    }

    write_csv(dirs["analysis_csv"] / "frame-index.csv", frame_rows, ["id", "timestamp", "clock", "kind", "relative_path", "path"])
    write_csv(dirs["analysis_csv"] / "scene-frame-index.csv", scene_frame_rows, ["id", "timestamp", "clock", "kind", "relative_path", "path"])
    write_csv(dirs["analysis_csv"] / "scene-cuts.csv", scene_rows, ["id", "start", "end", "duration"])
    (dirs["analysis_csv"] / "segments-draft.json").write_text(json.dumps(draft_segments, ensure_ascii=False, indent=2), encoding="utf-8")
    case_seed_path = dirs["json"] / "case_seed.json"
    case_seed_path.write_text(json.dumps(meta_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    shots_template = []
    for seg in draft_segments[:max_segments]:
        shots_template.append({
            "id": seg["id"],
            "title": "replace after visual review",
            "start": seg["start"],
            "end": seg["end"],
            "suggested_duration": "",
            "priority": "recommended",
            "subtitle": "",
            "visual": "",
            "action_emotion": "",
            "function_bridge": "",
            "asset_ref": f"image {seg['id']}",
            "evidence": "",
            "sound_design": "",
            "subtitle_design": "",
            "transition": "",
            "single_shot_prompt": "",
            "negative_prompt": "",
            "generation_notes": "",
        })

    analysis_template = {
        "case": {
            "title": title,
            "source_platform": args.source_platform,
            "video_type": "determine after frame/transcript review",
            "production_goal": "",
            "original_duration": round(duration, 2),
            "aspect_ratio_profile": aspect.get("label"),
            "effective_shot_count": len(shots_template),
            "asr_status": "review available transcript/srt or visual subtitles; do not invent exact speech",
            "outputs": ["html", "1-3 markdown files", "standard Excel storyboard", "shot clips", "prompt pack"],
            "one_sentence": "",
            "core_reusable_value": "",
        },
        "report_theme": {"name": "auto", "reason": "adapt to source video style"},
        "adaptive_strategy": {
            "segmentation_basis": "determine after review",
            "shot_count_policy": target_shot_range(duration),
            "primary_audience_use": "reference decomposition and AI-video prompt production",
            "compression_targets": default_compression_targets(duration),
        },
        "rebuild_judgment": {"decision": "", "auto_split_limitations": "", "tags": []},
        "story_chain": [],
        "chapter_map": [],
        "stages": [],
        "style_layer": {
            "visual_style": "",
            "color_light": "",
            "camera_language": "",
            "editing_rhythm": "",
            "sound_subtitle": "",
            "authenticity_constraints": "",
            "reuse_boundaries": "",
            "reusable_prompt_block": "",
        },
        "asr_summary": {"note": "", "rows": []},
        "shots": shots_template,
        "assets": [],
        "seconds_scripts": {
            "complete_45_55": [],
            "compressed_24_30": [],
            "custom_variants": [],
        },
        "prompt_packs": [],
        "full_submission_prompt": "",
        "compressed_6_frame_prompt": "",
        "production_checklist": {
            "must_preserve": [],
            "can_compress": [],
            "risks": [],
            "generation_tips": [],
        },
        "path_notes": [
            {"label": "project", "path": project.as_posix()},
            {"label": "source video", "path": input_video.as_posix()},
            {"label": "frame index", "path": (dirs["analysis_csv"] / "frame-index.csv").as_posix()},
            {"label": "contact sheet", "path": (contact.as_posix() if contact else "")},
            {"label": "analysis shot clips", "path": dirs["analysis_clips"].as_posix()},
        ],
    }
    analysis_template_path = dirs["json"] / "analysis_template.json"
    analysis_template_path.write_text(json.dumps(analysis_template, ensure_ascii=False, indent=2), encoding="utf-8")

    inspection = f"""# Inspection brief

Title: {title}
Duration: {duration:.2f}s
Aspect: {aspect.get('label')}
Audio: {'yes' if astream else 'no'}
Scene candidates: {len(cuts)} ({scene_density} per minute, {video_profile['scene_density_hint']})
Suggested final shot policy: {target_shot_range(duration)}
Compression targets: {', '.join(default_compression_targets(duration))}

## Files to inspect

- Timeline contact sheet: `{meta_summary['frame_contact_sheet']}`
- Scene contact sheet: `{meta_summary['scene_contact_sheet']}`
- Frame index: `{meta_summary['frame_index']}`
- Scene candidates: `{meta_summary['scene_cuts']}`
- Draft segments: `{meta_summary['draft_segments']}`
- Transcript/SRT: `{copied_transcript or copied_srt or 'not provided'}`

## Analysis instruction

Classify the actual video type first, then choose the decomposition model. Produce `json/analysis.json` from the prepared evidence; do not keep placeholders. The final report should be adaptive: theme, shot count, section emphasis, prompt wording, and compression variants should match the source video. `{rel(analysis_template_path, project)}` is only a schema-oriented fallback reference.
"""
    inspection_brief_path = dirs["report_md"] / "inspection_brief.md"
    inspection_brief_path.write_text(inspection, encoding="utf-8")

    next_steps = f"""# Next steps

1. Inspect `{meta_summary['frame_contact_sheet']}` and `{meta_summary['frame_index']}`.
2. Review transcript/SRT/audio in `{rel(dirs['asr'], project)}` if available.
3. Create a semantically grounded `json/analysis.json`:

```bash
python {SCRIPT_DIR.joinpath('semantic_analysis.py').as_posix()} --project {project.as_posix()} --draft-json {dirs['json'].joinpath('analysis_draft.json').as_posix()} --out {project.as_posix()}/json/analysis.json --language {args.language}
```
4. Validate:

```bash
python {SCRIPT_DIR.joinpath('validate_analysis.py').as_posix()} --project {project.as_posix()} --analysis-json {project.as_posix()}/json/analysis.json --strict
```

5. Cut shot clips:

```bash
python {SCRIPT_DIR.joinpath('split_video.py').as_posix()} --video {input_video.as_posix()} --analysis-json {project.as_posix()}/json/analysis.json --out {dirs['analysis_clips'].as_posix()}
```

6. Render:

```bash
python {SCRIPT_DIR.joinpath('render_case.py').as_posix()} --project {project.as_posix()} --analysis-json {project.as_posix()}/json/analysis.json
```

Fast skeleton option:

```bash
python {SCRIPT_DIR.joinpath('draft_analysis.py').as_posix()} --project {project.as_posix()} --out {dirs['json'].joinpath('analysis_draft_auto.json').as_posix()} --language {args.language}
```

Template fallback only:

```bash
python {SCRIPT_DIR.joinpath('generate_case.py').as_posix()} --video {input_video.as_posix()} --out {project.as_posix()} --accept-draft-as-final
```
"""
    readme_next_steps_path = dirs["report_md"] / "README_NEXT_STEPS.md"
    readme_next_steps_path.write_text(next_steps, encoding="utf-8")

    print(json.dumps({
        "project": project.as_posix(),
        "work_dir": dirs["work"].as_posix(),
        "case_seed": case_seed_path.as_posix(),
        "analysis_template": analysis_template_path.as_posix(),
        "inspection_brief": inspection_brief_path.as_posix(),
        "next_steps": readme_next_steps_path.as_posix(),
        "contact_sheet": (contact.as_posix() if contact else ""),
        "scene_contact_sheet": (scene_contact.as_posix() if scene_contact else ""),
        "frames": len(frame_rows),
        "scene_cuts": len(cuts),
        "draft_segments": len(draft_segments),
        "duration": duration,
        "video_profile": video_profile,
        "asr_status": asr_status,
        "preferred_theme": args.theme,
        "preferred_language": args.language,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
