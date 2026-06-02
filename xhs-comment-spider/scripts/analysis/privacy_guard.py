#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

from scripts.shared._common import normalize_text, save_json, sha8

USER_ID_KEYS = {"user_id", "userid", "uid"}
USER_NAME_KEYS = {"user_name", "username", "userName", "nickname", "nick_name", "display_name", "displayName"}
AVATAR_KEYS = {"avatar", "avatar_url", "avatarUrl", "head_url", "headUrl"}
CONTACT_FIELD_KEYS = {"phone", "mobile", "email", "wechat", "weixin", "wx", "vx"}
REDACT_KEYS = USER_ID_KEYS | USER_NAME_KEYS | AVATAR_KEYS | CONTACT_FIELD_KEYS
CONTACT_PATTERNS = [
    (re.compile(r"\b1[3-9]\d{9}\b"), "[PHONE]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[EMAIL]"),
    (re.compile(r"(?:wx|vx|wechat)[:：]?\s*[A-Za-z0-9_-]{4,}", re.IGNORECASE), "[WECHAT]"),
]
ALLOWED_RAW_KEYS = {
    "comment_id",
    "parent_comment_id",
    "is_reply",
    "note_id",
    "note_url",
    "note_title",
    "content",
    "published_at",
    "like_count",
}



def resolve_privacy_config(config: dict[str, Any] | None = None) -> dict[str, Any]:
    source = config or {}
    allowed_raw_keys = source.get("allowed_raw_comment_keys")
    resolved = {
        "hash_user_id": bool(source.get("hash_user_id", True)),
        "strip_user_name": bool(source.get("strip_user_name", True)),
        "strip_avatar": bool(source.get("strip_avatar", True)),
        "strip_contact_fields": bool(source.get("strip_contact_fields", True)),
        "mask_contact_patterns": bool(source.get("mask_contact_patterns", True)),
        "allowed_raw_comment_keys": set(allowed_raw_keys) if isinstance(allowed_raw_keys, list) and allowed_raw_keys else set(ALLOWED_RAW_KEYS),
    }
    return resolved



def sanitize_text(value: str, mask_contact_patterns: bool = True) -> str:
    text = normalize_text(value)
    if not mask_contact_patterns:
        return text
    for pattern, replacement in CONTACT_PATTERNS:
        text = pattern.sub(replacement, text)
    return text



def _should_drop_key(key: str, privacy_cfg: dict[str, Any], *, in_raw_comment: bool = False) -> bool:
    if in_raw_comment and key not in privacy_cfg["allowed_raw_comment_keys"]:
        return True
    if key in USER_ID_KEYS:
        return bool(privacy_cfg["hash_user_id"])
    if key in USER_NAME_KEYS:
        return bool(privacy_cfg["strip_user_name"])
    if key in AVATAR_KEYS:
        return bool(privacy_cfg["strip_avatar"])
    if key in CONTACT_FIELD_KEYS:
        return bool(privacy_cfg["strip_contact_fields"])
    return False



def sanitize_value(value: Any, privacy_cfg: dict[str, Any], *, in_raw_comment: bool = False) -> Any:
    if isinstance(value, str):
        return sanitize_text(value, mask_contact_patterns=privacy_cfg["mask_contact_patterns"])
    if isinstance(value, list):
        return [sanitize_value(item, privacy_cfg, in_raw_comment=in_raw_comment) for item in value]
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for key, item in value.items():
            if _should_drop_key(key, privacy_cfg, in_raw_comment=in_raw_comment):
                continue
            result[key] = sanitize_value(item, privacy_cfg, in_raw_comment=False)
        return result
    return value



def sanitize_comment_row(row: dict[str, Any], allowed_raw_keys: set[str] | None = None, config: dict[str, Any] | None = None) -> dict[str, Any]:
    privacy_cfg = resolve_privacy_config({**(config or {}), "allowed_raw_comment_keys": sorted(allowed_raw_keys) if allowed_raw_keys is not None else (config or {}).get("allowed_raw_comment_keys")})
    row = dict(row)
    user_id = str(row.get("user_id") or row.get("userId") or row.get("uid") or "")
    if privacy_cfg["hash_user_id"] and user_id:
        row["user_id_hash"] = sha8(user_id)
    if privacy_cfg["hash_user_id"]:
        for key in USER_ID_KEYS:
            row.pop(key, None)
    if privacy_cfg["strip_user_name"]:
        for key in USER_NAME_KEYS:
            row.pop(key, None)
    if privacy_cfg["strip_avatar"]:
        for key in AVATAR_KEYS:
            row.pop(key, None)
    if privacy_cfg["strip_contact_fields"]:
        for key in CONTACT_FIELD_KEYS:
            row.pop(key, None)
    if "content" in row:
        row["content"] = sanitize_text(str(row.get("content") or ""), mask_contact_patterns=privacy_cfg["mask_contact_patterns"])
    raw = row.get("raw_comment")
    if isinstance(raw, dict):
        row["raw_comment"] = sanitize_value(raw, privacy_cfg, in_raw_comment=True)
    return row



def sanitize_rows(rows: list[dict[str, Any]], allowed_raw_keys: set[str] | None = None, config: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    return [sanitize_comment_row(row, allowed_raw_keys=allowed_raw_keys, config=config) for row in rows]



def _find_leaks(value: Any, path: str = "") -> list[str]:
    leaks: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in REDACT_KEYS:
                leaks.append(f"{path}.{key}".strip("."))
            leaks.extend(_find_leaks(item, f"{path}.{key}".strip(".")))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            leaks.extend(_find_leaks(item, f"{path}[{index}]") )
    elif isinstance(value, str):
        for pattern, _ in CONTACT_PATTERNS:
            if pattern.search(value):
                leaks.append(path or "$")
                break
    return leaks



def audit_run(run_dir: Path) -> dict[str, Any]:
    report: dict[str, Any] = {"artifacts": {}, "passed": True, "leak_count": 0}
    targets = ["raw_comments.json", "filtered_comment.json", "signal_comments.csv", "true_demand_comments.csv"]
    for name in targets:
        path = run_dir / name
        if not path.exists():
            continue
        if path.suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
            leaks = _find_leaks(data)
        else:
            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            leaks = _find_leaks(rows)
        report["artifacts"][name] = {"path": str(path), "leaks": leaks[:50], "passed": not leaks}
        report["leak_count"] += len(leaks)
    report["passed"] = report["leak_count"] == 0
    return report



def sanitize_artifacts(run_dir: Path, config: dict[str, Any] | None = None) -> dict[str, Any]:
    privacy_cfg = resolve_privacy_config(config)
    allowed_raw_keys = privacy_cfg["allowed_raw_comment_keys"]
    if (run_dir / "raw_comments.json").exists():
        rows = json.loads((run_dir / "raw_comments.json").read_text(encoding="utf-8"))
        save_json(run_dir / "raw_comments.json", sanitize_rows(rows, allowed_raw_keys=allowed_raw_keys, config=privacy_cfg))
    if (run_dir / "filtered_comment.json").exists():
        rows = json.loads((run_dir / "filtered_comment.json").read_text(encoding="utf-8"))
        save_json(run_dir / "filtered_comment.json", sanitize_rows(rows, allowed_raw_keys=allowed_raw_keys, config=privacy_cfg))
    audit = audit_run(run_dir)
    audit["config"] = {
        "hash_user_id": privacy_cfg["hash_user_id"],
        "strip_user_name": privacy_cfg["strip_user_name"],
        "strip_avatar": privacy_cfg["strip_avatar"],
        "strip_contact_fields": privacy_cfg["strip_contact_fields"],
        "mask_contact_patterns": privacy_cfg["mask_contact_patterns"],
        "allowed_raw_comment_keys": sorted(allowed_raw_keys),
    }
    save_json(run_dir / "privacy_audit.json", audit)
    return audit



def main() -> None:
    parser = argparse.ArgumentParser(description="Sanitize and audit xhs-comment-crawl artifacts")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = sanitize_artifacts(Path(args.run_dir).expanduser().resolve())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"passed={report.get('passed')} leak_count={report.get('leak_count')}")


if __name__ == "__main__":
    main()
