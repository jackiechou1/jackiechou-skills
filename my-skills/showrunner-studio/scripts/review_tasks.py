#!/usr/bin/env python3
"""Build heuristic review artifacts for image and video task outputs."""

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


def resolve_path(project_dir: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() else project_dir / path


def score_task(project_dir: Path, task: dict, status_map: dict[str, str], image_lookup: dict[str, dict] | None = None, threshold: float = 0.75) -> dict:
    output_path = resolve_path(project_dir, task.get("output_path") or task.get("expected_output"))
    metadata_path = resolve_path(project_dir, task.get("metadata_path"))
    output_exists = bool(output_path and output_path.exists())
    metadata_exists = bool(metadata_path and metadata_path.exists())
    checks = [
        {"name": "status_succeeded", "weight": 0.2, "passed": task.get("status") in SUCCESS_STATUSES},
        {"name": "output_exists", "weight": 0.3, "passed": output_exists},
        {"name": "metadata_exists", "weight": 0.1, "passed": metadata_exists},
        {"name": "prompt_present", "weight": 0.1, "passed": len(str(task.get("prompt", "")).strip()) >= 40},
        {"name": "continuity_present", "weight": 0.1, "passed": bool(task.get("continuity_bundle") or task.get("reference_keys"))},
        {"name": "review_checklist_present", "weight": 0.05, "passed": bool(task.get("review_checklist"))},
        {"name": "provider_trace_present", "weight": 0.05, "passed": bool(task.get("worker_result") or task.get("provider_response"))},
        {"name": "dependencies_ready", "weight": 0.1, "passed": all(status_map.get(dep) in SUCCESS_STATUSES for dep in task.get("depends_on", []))},
    ]
    if task.get("kind") == "video" and image_lookup is not None and task.get("source_image_task_id"):
        image_task = image_lookup.get(task["source_image_task_id"])
        image_ok = bool(image_task) and image_task.get("status") in SUCCESS_STATUSES
        checks.append({"name": "source_image_ready", "weight": 0.1, "passed": image_ok})
    total = sum(item["weight"] for item in checks)
    score = sum(item["weight"] for item in checks if item["passed"]) / total if total else 0.0
    if task.get("status") in {"planned", "queued", "queued_browser", "submitted", "claimed", "running"} and not output_exists:
        review_status = "not_ready"
    elif score >= threshold and output_exists:
        review_status = "pass"
    elif int(task.get("retry_count", 0)) < int(task.get("max_retries", 2)):
        review_status = "retryable"
    else:
        review_status = "manual_review"
    return {
        "task_id": task["task_id"],
        "review_score": round(score, 4),
        "review_status": review_status,
        "reasons": [item["name"] for item in checks if not item["passed"]],
        "checks": checks,
        "reviewed_at": now_iso(),
    }


def build_report(project_dir: Path, kind: str, threshold: float) -> dict:
    task_file = project_dir / ("image_tasks.json" if kind == "image" else "video_tasks.json")
    payload = load_json(task_file)
    status_map = {}
    image_lookup = {}
    for candidate in ["image_tasks.json", "video_tasks.json"]:
        path = project_dir / candidate
        if not path.exists():
            continue
        candidate_payload = load_json(path)
        for task in candidate_payload.get("tasks", []):
            status_map[task["task_id"]] = task.get("status")
            if candidate == "image_tasks.json":
                image_lookup[task["task_id"]] = task
    items = []
    summary = {"pass": 0, "retryable": 0, "manual_review": 0, "not_ready": 0}
    for task in payload.get("tasks", []):
        task["kind"] = kind
        review = score_task(project_dir, task, status_map=status_map, image_lookup=image_lookup if kind == "video" else None, threshold=threshold)
        items.append(review)
        summary[review["review_status"]] += 1
    return {
        "project_id": payload.get("project_id"),
        "kind": kind,
        "threshold": threshold,
        "summary": summary,
        "items": items,
        "generated_at": now_iso(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_dir")
    parser.add_argument("--kind", default="all", choices=["image", "video", "all"])
    parser.add_argument("--threshold", type=float, default=0.75)
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    kinds = [args.kind] if args.kind in {"image", "video"} else ["image", "video"]
    for kind in kinds:
        report = build_report(project_dir, kind, threshold=args.threshold)
        out = project_dir / ("image_review.json" if kind == "image" else "video_review.json")
        save_json(out, report)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
