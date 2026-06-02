#!/usr/bin/env python3
"""Simulate a queue worker that claims tasks and emits result manifests."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

_ONE_PIXEL_PNG = bytes.fromhex(
    '89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b49444154789c63fcff1f0003030200eed9c55d0000000049454e44ae426082'
)


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def touch_output(path: Path, kind: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if kind == "image":
        path.write_bytes(_ONE_PIXEL_PNG)
    else:
        path.write_bytes(b"")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_dir")
    parser.add_argument("--worker-id", default="manual-worker")
    parser.add_argument("--kind", default="all", choices=["image", "video", "all"])
    parser.add_argument("--max-claims", type=int, default=10)
    parser.add_argument("--fail-every", type=int, default=0)
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    pending_dir = project_dir / "80_queue" / "pending"
    claimed_dir = project_dir / "80_queue" / "claimed"
    results_dir = project_dir / "80_queue" / "results"
    archive_dir = project_dir / "80_queue" / "archive"

    claims = sorted(path for path in pending_dir.glob("*.json") if path.is_file())
    processed = 0
    for claim_index, claim_path in enumerate(claims, start=1):
        if processed >= args.max_claims:
            break
        payload = load_json(claim_path)
        kind = payload.get("kind") or ("image" if payload.get("task_id", "").startswith("img-") else "video")
        if args.kind != "all" and kind != args.kind:
            continue
        target_claim = claimed_dir / f"{args.worker_id}__{payload['task_id']}.json"
        target_claim.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(claim_path), str(target_claim))
        payload["worker_id"] = args.worker_id
        payload["claimed_at"] = now_iso()
        save_json(target_claim, payload)

        failed = bool(args.fail_every and claim_index % args.fail_every == 0)
        result = {
            "task_id": payload["task_id"],
            "kind": kind,
            "status": "failed" if failed else "succeeded",
            "worker_id": args.worker_id,
            "reason": "simulated worker failure" if failed else None,
            "payload": {"retryable": failed},
            "created_at": now_iso(),
        }
        if not failed:
            output_path = Path(payload.get("expected_output") or f"outputs/{payload['task_id']}")
            output_target = output_path if output_path.is_absolute() else project_dir / output_path
            touch_output(output_target, kind)
            result["output_path"] = str(output_target)
        save_json(results_dir / f"{payload['task_id']}.{result['status']}.json", result)
        shutil.move(str(target_claim), str(archive_dir / target_claim.name))
        processed += 1

    print(json.dumps({"processed": processed, "worker_id": args.worker_id}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
