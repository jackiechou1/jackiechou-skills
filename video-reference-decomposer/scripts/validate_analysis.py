#!/usr/bin/env python3
"""Validate adaptive analysis.json timing, schema quality, and render readiness."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

WORK_DIR_NAME = "_work"
PLACEHOLDER_PATTERNS = [
    r"replace after visual review",
    r"adaptive beat / refine after review",
    r"automatic draft",
    r"auto-inferred from title/platform",
    r"this is a renderable generic draft",
    r"根据关键帧把主体",
    r"主体、场景和正在发生的状态讲清楚",
    r"说明这一镜为何存在",
    r"这是一份可直接渲染的通用初稿",
    r"可直接渲染的通用初稿",
    r"短视频参考案例",
    r"按观看入口、过程推进、结果回报和收束记忆点组织",
]


def load(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def add(msg: str, bucket: List[str]) -> None:
    bucket.append(msg)


def as_float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except Exception:
        return None


def nonempty(x: Any) -> bool:
    return bool(str(x or "").strip())


def has_placeholder_text(value: Any) -> bool:
    text = str(value or "").strip()
    if not text:
        return False
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in PLACEHOLDER_PATTERNS)


def find_project_file(project: Path, *parts: str) -> Path:
    candidates = [project.joinpath(*parts)]
    if len(parts) == 1:
        candidates.append(project / "json" / parts[0])
    if parts:
        head, tail = parts[0], parts[1:]
        if head in {"01-analysis", "analysis"}:
            candidates.extend([
                project / "analysis" / Path(*tail),
                project / "analysis" / "csv" / Path(*tail),
            ])
        elif head in {"02-report", "report"}:
            candidates.extend([
                project / "report" / Path(*tail),
                project / "report" / "html" / Path(*tail),
                project / "report" / "md" / Path(*tail),
                project / "report" / "json" / Path(*tail),
            ])
    candidates.append(project / WORK_DIR_NAME / Path(*parts))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def main() -> int:
    ap = argparse.ArgumentParser(description="validate video decomposition analysis json")
    ap.add_argument("--project", required=True)
    ap.add_argument("--analysis-json", required=True)
    ap.add_argument("--strict", action="store_true", help="treat quality warnings as errors")
    args = ap.parse_args()
    project = Path(args.project).expanduser().resolve()
    path = Path(args.analysis_json).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"analysis json not found: {path}")
    data = load(path)
    seed_path = find_project_file(project, "case_seed.json")
    duration = None
    if seed_path.exists():
        try:
            duration = float(load(seed_path).get("duration", 0.0))
        except Exception:
            duration = None

    errors: List[str] = []
    warnings: List[str] = []

    case = data.get("case")
    if not isinstance(case, dict):
        add("missing top-level case object", errors)
        case = {}
    for key in ("title", "original_duration", "effective_shot_count", "one_sentence", "core_reusable_value"):
        if not nonempty(case.get(key)):
            add(f"case: missing or empty {key}", warnings)
    for key in ("title", "one_sentence", "core_reusable_value"):
        if has_placeholder_text(case.get(key)):
            add(f"case: {key} still looks like draft placeholder text", warnings)
    profile = data.get("content_profile") if isinstance(data.get("content_profile"), dict) else {}
    if not (nonempty(case.get("video_type")) or nonempty(profile.get("content_type"))):
        add("missing adaptive video type: use case.video_type or content_profile.content_type", warnings)

    theme = data.get("report_theme", {})
    allowed_themes = (
        "auto",
        "editorial",
        "warm",
        "cool",
        "dark",
        "tech",
        "documentary",
        "nature",
        "luxury",
        "cute",
        "minimal",
        "clean",
        "business",
        "premium",
        "cute-pet",
    )
    theme_name = str(theme.get("name", "auto")).strip().lower() if isinstance(theme, dict) else str(theme or "auto").strip().lower()
    if theme and theme_name not in allowed_themes:
        add(f"report_theme: unknown name '{theme_name}'", warnings)

    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        add("missing non-empty shots list", errors)
    else:
        last_start = -1.0
        seen_ids = set()
        director_keys = ("shot_size", "framing", "camera_angle", "camera_movement", "lens", "focal_length", "composition", "lighting", "blocking")
        has_director_detail = False
        for i, shot in enumerate(shots, 1):
            sid = shot.get("id", i)
            if sid in seen_ids:
                add(f"shot {sid}: duplicate id", errors)
            seen_ids.add(sid)
            start = as_float(shot.get("start"))
            end = as_float(shot.get("end"))
            if start is None or end is None:
                add(f"shot {sid}: start/end must be numeric", errors)
                continue
            if start < 0:
                add(f"shot {sid}: start is negative", errors)
            if end <= start:
                add(f"shot {sid}: end must be greater than start", errors)
            if start < last_start:
                add(f"shot {sid}: shots are not sorted by start time", warnings)
            if last_start >= 0 and start - last_start > 90 and duration and duration <= 300:
                add(f"shot {sid}: large gap before this shot; verify no production beat is missing", warnings)
            last_start = start
            if duration and end > duration + 0.5:
                add(f"shot {sid}: end {end} exceeds video duration {duration:.2f}", errors)
            for key in ("title", "visual", "function_bridge", "single_shot_prompt"):
                if not nonempty(shot.get(key)):
                    add(f"shot {sid}: missing {key}", warnings)
                elif has_placeholder_text(shot.get(key)):
                    add(f"shot {sid}: {key} still looks like draft placeholder text", warnings)
            if has_placeholder_text(shot.get("action_emotion")):
                add(f"shot {sid}: action_emotion still looks like draft placeholder text", warnings)
            if any(nonempty(shot.get(key)) for key in director_keys):
                has_director_detail = True
            priority = str(shot.get("priority", "")).strip()
            if priority not in ("must_keep", "recommended", "optional"):
                add(f"shot {sid}: priority should be must_keep/recommended/optional, got '{priority}'", warnings)
            if not nonempty(shot.get("suggested_duration")):
                add(f"shot {sid}: missing suggested_duration", warnings)
        if not has_director_detail:
            add("shots: no director-level camera/framing/composition fields found; the storyboard workbook will be less useful", warnings)

    for key in ("style_layer", "seconds_scripts"):
        if key not in data:
            add(f"missing top-level section: {key}", warnings)

    style = data.get("style_layer", {})
    if isinstance(style, dict):
        for key in ("visual_style", "camera_language", "editing_rhythm", "reusable_prompt_block"):
            if not nonempty(style.get(key)):
                add(f"style_layer: missing {key}", warnings)

    scripts = data.get("seconds_scripts", {})
    if not isinstance(scripts, dict) or not scripts:
        add("seconds_scripts: missing script variants", warnings)
    else:
        has_rows = False
        for key, value in scripts.items():
            if isinstance(value, list) and value:
                if key in ("custom_variants", "custom_versions"):
                    for v in value:
                        if isinstance(v, dict) and v.get("rows"):
                            has_rows = True
                else:
                    has_rows = True
                    for row in value:
                        if isinstance(row, dict) and has_placeholder_text(row.get("content")):
                            add(f"seconds_scripts.{key}: contains placeholder-style timing copy", warnings)
        if not has_rows:
            add("seconds_scripts: no non-empty timing rows", warnings)

    prompt_packs = data.get("prompt_packs", [])
    if prompt_packs and not isinstance(prompt_packs, list):
        add("prompt_packs must be a list", warnings)
    if not prompt_packs and not nonempty(data.get("full_submission_prompt")):
        add("missing prompt_packs or full_submission_prompt", warnings)
    for key in ("full_submission_prompt", "compressed_6_frame_prompt"):
        if has_placeholder_text(data.get(key)):
            add(f"{key}: still looks like draft placeholder text", warnings)

    assets = data.get("assets", [])
    if assets and not isinstance(assets, list):
        add("assets must be a list", warnings)
    for section in data.get("custom_sections") or []:
        if isinstance(section, dict):
            if has_placeholder_text(section.get("title")) or has_placeholder_text(section.get("body")):
                add("custom_sections: still contains draft placeholder text", warnings)

    if args.strict and warnings:
        errors.extend(["strict: " + w for w in warnings])

    result = {"ok": not errors, "errors": errors, "warnings": warnings, "analysis_json": path.as_posix()}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
