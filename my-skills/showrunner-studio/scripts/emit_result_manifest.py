#!/usr/bin/env python3
"""Emit a simple worker result manifest."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("task_id")
    parser.add_argument("kind", choices=["image", "video"])
    parser.add_argument("status", choices=["succeeded", "failed"])
    parser.add_argument("--worker-id", default="manual-worker")
    parser.add_argument("--output-path")
    parser.add_argument("--reason")
    parser.add_argument("--retryable", action="store_true")
    parser.add_argument("--out", default="result_manifest.json")
    args = parser.parse_args()

    payload = {
        "task_id": args.task_id,
        "kind": args.kind,
        "status": args.status,
        "worker_id": args.worker_id,
        "output_path": args.output_path,
        "reason": args.reason,
        "payload": {"retryable": args.retryable},
        "created_at": now_iso(),
    }
    target = Path(args.out).resolve()
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
