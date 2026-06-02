#!/usr/bin/env python3
"""Validate a showrunner project package directory."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED = {
    "project_brief.json": [
        "project_id", "title", "logline", "format", "target_duration_sec", "visual_style", "providers",
    ],
    "story_bible.json": [
        "project_id", "title", "logline", "theme", "world_rules", "scene_outline",
    ],
    "character_bible.json": ["project_id", "characters"],
    "continuity_pack.json": ["project_id", "style_anchor", "character_anchors", "location_anchors", "scene_reference_plan"],
    "scene_list.json": ["project_id", "scenes"],
    "shot_list.json": ["project_id", "shots"],
    "image_tasks.json": ["project_id", "tasks"],
    "video_tasks.json": ["project_id", "tasks"],
    "run_manifest.json": [
        "project_id", "title", "image_provider", "video_provider", "shot_count", "image_task_count", "video_task_count",
    ],
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("package_dir")
    args = parser.parse_args()

    package_dir = Path(args.package_dir).resolve()
    errors: list[str] = []

    for filename, keys in REQUIRED.items():
        target = package_dir / filename
        if not target.exists():
            errors.append(f"missing file: {filename}")
            continue
        try:
            payload = load_json(target)
        except Exception as exc:
            errors.append(f"invalid json in {filename}: {exc}")
            continue
        missing_keys = [key for key in keys if key not in payload]
        if missing_keys:
            errors.append(f"{filename} missing keys: {', '.join(missing_keys)}")

    if errors:
        print("package validation failed")
        for item in errors:
            print(f"- {item}")
        raise SystemExit(1)

    print("package validation passed")


if __name__ == "__main__":
    main()
