#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from scripts.shared._common import save_json, slugify



def _now() -> int:
    return int(time.time())


STAGE_NAMES = ["discovery", "crawling", "mining", "clustering", "privacy", "evaluation", "reporting"]



def default_state(topic: str, mode: str, config_meta: dict[str, Any] | None = None) -> dict[str, Any]:
    ts = _now()
    return {
        "version": 4,
        "topic": topic,
        "mode": mode,
        "created_at": ts,
        "updated_at": ts,
        "config_meta": config_meta or {},
        "stages": {name: {"status": "pending", "updated_at": ts, "detail": ""} for name in STAGE_NAMES},
        "notes": {},
        "artifacts": {},
        "metrics": {},
    }



def load_state(path: Path, topic: str = "", mode: str = "", config_meta: dict[str, Any] | None = None) -> dict[str, Any]:
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data.setdefault("notes", {})
            data.setdefault("artifacts", {})
            data.setdefault("metrics", {})
            data.setdefault("stages", {})
            for name in STAGE_NAMES:
                data["stages"].setdefault(name, {"status": "pending", "updated_at": _now(), "detail": ""})
            for entry in data["notes"].values():
                if isinstance(entry, dict):
                    entry.setdefault("failure_category", "")
                    entry.setdefault("retryable", False)
                    entry.setdefault("last_backoff_seconds", 0)
            return data
    return default_state(topic=topic, mode=mode, config_meta=config_meta)



def save_state(path: Path, state: dict[str, Any]) -> Path:
    state["updated_at"] = _now()
    return save_json(path, state)



def update_stage(state: dict[str, Any], stage: str, status: str, detail: str = "") -> None:
    state.setdefault("stages", {})[stage] = {"status": status, "updated_at": _now(), "detail": detail}



def set_artifact(state: dict[str, Any], name: str, path: Path | str) -> None:
    state.setdefault("artifacts", {})[name] = str(path)



def set_metric(state: dict[str, Any], name: str, value: Any) -> None:
    state.setdefault("metrics", {})[name] = value



def note_key(note: dict[str, Any]) -> str:
    return str(note.get("feed_id") or note.get("note_id") or note.get("url") or note.get("note_url") or "unknown")



def register_notes(state: dict[str, Any], notes: list[dict[str, Any]]) -> None:
    bucket = state.setdefault("notes", {})
    for note in notes:
        key = note_key(note)
        bucket.setdefault(
            key,
            {
                "note_title": note.get("title") or note.get("note_title") or key,
                "note_url": note.get("url") or note.get("note_url") or "",
                "status": "pending",
                "attempts": 0,
                "updated_at": _now(),
                "checkpoint": "",
                "comment_count": 0,
                "last_error": "",
                "failure_category": "",
                "retryable": False,
                "last_backoff_seconds": 0,
            },
        )



def mark_note_status(
    state: dict[str, Any],
    note: dict[str, Any],
    status: str,
    *,
    checkpoint: str = "",
    comment_count: int | None = None,
    error: str = "",
    category: str = "",
    retryable: bool | None = None,
    backoff_seconds: int | None = None,
) -> None:
    register_notes(state, [note])
    key = note_key(note)
    entry = state["notes"][key]
    if status in {"running", "failed", "completed"}:
        entry["attempts"] = int(entry.get("attempts", 0)) + (1 if status == "running" else 0)
    entry["status"] = status
    entry["updated_at"] = _now()
    if checkpoint:
        entry["checkpoint"] = checkpoint
    if comment_count is not None:
        entry["comment_count"] = int(comment_count)
    if error:
        entry["last_error"] = error
    if status == "running":
        entry["failure_category"] = ""
        entry["retryable"] = False
        entry["last_backoff_seconds"] = 0
    if category:
        entry["failure_category"] = category
    if retryable is not None:
        entry["retryable"] = bool(retryable)
    if backoff_seconds is not None:
        entry["last_backoff_seconds"] = int(backoff_seconds)



def checkpoint_path(run_dir: Path, note: dict[str, Any]) -> Path:
    safe_key = slugify(note_key(note))[:120]
    return run_dir / "checkpoints" / "comments" / f"{safe_key}.json"



def pending_notes(state: dict[str, Any], notes: list[dict[str, Any]], retry_failed: bool = True, max_attempts: int | None = None) -> list[dict[str, Any]]:
    register_notes(state, notes)
    result: list[dict[str, Any]] = []
    for note in notes:
        entry = state["notes"][note_key(note)]
        status = entry.get("status")
        attempts = int(entry.get("attempts", 0))
        if status == "completed":
            continue
        if status == "failed" and not retry_failed:
            continue
        if max_attempts is not None and attempts >= max_attempts:
            continue
        result.append(note)
    return result



def load_checkpoint_rows(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []



def merge_checkpoint_rows(paths: list[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for path in paths:
        for row in load_checkpoint_rows(path):
            key = str(row.get("comment_id") or f"{row.get('note_id')}|{row.get('content')}")
            if key in seen:
                continue
            seen.add(key)
            rows.append(row)
    return rows



def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect xhs-comment-crawl run state")
    parser.add_argument("--state-file", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    state = load_state(Path(args.state_file).expanduser().resolve())
    if args.json:
        print(json.dumps(state, ensure_ascii=False, indent=2))
    else:
        print(f"topic={state.get('topic')}")
        for name, stage in state.get("stages", {}).items():
            print(f"{name}: {stage.get('status')} ({stage.get('detail')})")
        print(f"notes={len(state.get('notes', {}))}")


if __name__ == "__main__":
    main()
