#!/usr/bin/env python3
"""Build run_manifest.json from other package files."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("package_dir")
    args = parser.parse_args()

    package_dir = Path(args.package_dir).resolve()
    brief = load_json(package_dir / "project_brief.json")
    continuity_pack = load_json(package_dir / "continuity_pack.json")
    shot_list = load_json(package_dir / "shot_list.json")
    image_tasks = load_json(package_dir / "image_tasks.json")
    video_tasks = load_json(package_dir / "video_tasks.json")

    batches = []
    for scene_id in sorted({shot["scene_id"] for shot in shot_list.get("shots", [])}):
        batches.append(
            {
                "batch_id": scene_id,
                "image_tasks": [task["task_id"] for task in image_tasks.get("tasks", []) if task.get("scene_id") == scene_id],
                "video_tasks": [task["task_id"] for task in video_tasks.get("tasks", []) if task.get("scene_id") == scene_id],
            }
        )

    manifest = {
        "project_id": brief["project_id"],
        "title": brief.get("title"),
        "image_provider": brief.get("providers", {}).get("image_default", "seedance-image"),
        "video_provider": brief.get("providers", {}).get("video_default", "seedance-video"),
        "shot_count": len(shot_list.get("shots", [])),
        "image_task_count": len(image_tasks.get("tasks", [])),
        "video_task_count": len(video_tasks.get("tasks", [])),
        "continuity": {
            "character_anchor_count": len(continuity_pack.get("character_anchors", {})),
            "location_anchor_count": len(continuity_pack.get("location_anchors", {})),
        },
        "batches": batches,
        "created_at": now_iso(),
    }

    save_json(package_dir / "run_manifest.json", manifest)
    print(f"wrote run_manifest.json to {package_dir}")


if __name__ == "__main__":
    main()
