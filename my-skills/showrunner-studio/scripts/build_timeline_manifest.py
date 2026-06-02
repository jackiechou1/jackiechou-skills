#!/usr/bin/env python3
"""Build a deterministic timeline manifest from successful video tasks."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

SUCCESS_STATUSES = {"mock_completed", "completed", "succeeded", "approved"}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def resolve_path(project_dir: Path, value: str | None) -> str | None:
    if not value:
        return None
    path = Path(value)
    return str(path if path.is_absolute() else project_dir / path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_dir")
    parser.add_argument("--require-review-pass", action="store_true")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    shot_list = load_json(project_dir / "shot_list.json")
    image_tasks = load_json(project_dir / "image_tasks.json") if (project_dir / "image_tasks.json").exists() else {"tasks": []}
    video_tasks = load_json(project_dir / "video_tasks.json")

    image_by_shot = {task.get("shot_id"): task for task in image_tasks.get("tasks", [])}
    scene_order = {}
    for order, shot in enumerate(shot_list.get("shots", []), start=1):
        scene_order.setdefault(shot.get("scene_id"), order)

    clips = []
    for shot in shot_list.get("shots", []):
        task = next((item for item in video_tasks.get("tasks", []) if item.get("shot_id") == shot.get("shot_id")), None)
        if not task or task.get("status") not in SUCCESS_STATUSES:
            continue
        if args.require_review_pass and task.get("review_status") not in {"pass", "approved"}:
            continue
        image_task = image_by_shot.get(shot.get("shot_id"))
        clips.append({
            "clip_id": f"clip-{shot['shot_id']}",
            "scene_id": shot.get("scene_id"),
            "shot_id": shot.get("shot_id"),
            "duration_sec": shot.get("duration_sec", task.get("duration_sec", 4)),
            "video_path": resolve_path(project_dir, task.get("output_path") or task.get("expected_output")),
            "image_path": resolve_path(project_dir, (image_task or {}).get("output_path") or (image_task or {}).get("expected_output")),
            "review_status": task.get("review_status"),
            "status": task.get("status"),
            "scene_sort_key": scene_order.get(shot.get("scene_id"), 999999),
            "shot_sort_key": shot.get("shot_index", 0),
        })

    clips = sorted(clips, key=lambda item: (item["scene_sort_key"], item["shot_sort_key"], item["shot_id"]))
    running_time = 0
    for index, clip in enumerate(clips, start=1):
        clip["timeline_order"] = index
        clip["timecode_in_sec"] = running_time
        running_time += clip["duration_sec"]
        clip["timecode_out_sec"] = running_time
        clip.pop("scene_sort_key", None)
        clip.pop("shot_sort_key", None)

    manifest = {
        "project_id": shot_list.get("project_id"),
        "generated_at": now_iso(),
        "clip_count": len(clips),
        "total_duration_sec": running_time,
        "clips": clips,
    }
    out = project_dir / "timeline_manifest.json"
    save_json(out, manifest)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
