#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.analysis.mining_core import normalize_row
from scripts.analysis.privacy_guard import sanitize_rows
from scripts.shared._common import as_int, extract_feed_id, extract_xsec_token, normalize_text, save_json
from scripts.shared.xhs_mcp_client import get_feed_detail


def _build_note_url(feed_id: str, xsec_token: str) -> str:
    if not feed_id:
        return ""
    if xsec_token:
        return f"https://www.xiaohongshu.com/explore/{feed_id}?xsec_token={xsec_token}"
    return f"https://www.xiaohongshu.com/explore/{feed_id}"


def load_notes(candidate_file: str = "", note_urls: list[str] | None = None) -> list[dict[str, Any]]:
    if candidate_file:
        data = json.loads(Path(candidate_file).expanduser().resolve().read_text(encoding="utf-8"))
        if isinstance(data, dict):
            rows = data.get("enriched") or data.get("items") or []
        elif isinstance(data, list):
            rows = data
        else:
            rows = []
        return [row for row in rows if isinstance(row, dict)]
    results: list[dict[str, Any]] = []
    for url in note_urls or []:
        results.append(
            {
                "url": url,
                "feed_id": extract_feed_id(url),
                "xsec_token": extract_xsec_token(url),
                "title": "",
                "note_title": "",
            }
        )
    return results


def _detail_payload(detail: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    payload = detail.get("data") if isinstance(detail.get("data"), dict) else detail
    note = payload.get("note") if isinstance(payload.get("note"), dict) else {}
    comments = payload.get("comments") if isinstance(payload.get("comments"), dict) else {}
    comment_list = comments.get("list") if isinstance(comments.get("list"), list) else []
    return note, [item for item in comment_list if isinstance(item, dict)]


def _normalize_comment(node: dict[str, Any], note_meta: dict[str, Any], note_title: str, parent_comment_id: str = "") -> dict[str, Any] | None:
    content = normalize_text(node.get("content") or "")
    if not content:
        return None
    user = node.get("userInfo") if isinstance(node.get("userInfo"), dict) else {}
    row = {
        "comment_id": str(node.get("id") or ""),
        "parent_comment_id": parent_comment_id,
        "is_reply": bool(parent_comment_id),
        "user_id": str(user.get("userId") or ""),
        "user_name": normalize_text(user.get("nickname") or user.get("nickName") or ""),
        "note_id": str(note_meta.get("feed_id") or note_meta.get("note_id") or ""),
        "note_url": str(note_meta.get("url") or note_meta.get("note_url") or ""),
        "note_title": note_title,
        "content": content,
        "published_at": str(node.get("createTime") or ""),
        "like_count": as_int(node.get("likeCount")),
        "raw_comment": node,
    }
    return normalize_row(row)


def _collect_comments(nodes: list[dict[str, Any]], note_meta: dict[str, Any], note_title: str, parent_comment_id: str = "") -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for node in nodes:
        row = _normalize_comment(node, note_meta, note_title, parent_comment_id=parent_comment_id)
        if not row:
            continue
        rows.append(row)
        sub_comments = node.get("subComments") if isinstance(node.get("subComments"), list) else []
        rows.extend(_collect_comments([item for item in sub_comments if isinstance(item, dict)], note_meta, note_title, parent_comment_id=row["comment_id"]))
    return rows


def _merge_rows(rows: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        key = row.get("comment_id") or f"{row.get('user_id')}|{row.get('content')}"
        if key in seen:
            continue
        seen.add(key)
        merged.append(row)
        if len(merged) >= limit:
            break
    return merged


def apply_reply_limit(rows: list[dict[str, Any]], reply_limit: int) -> list[dict[str, Any]]:
    if reply_limit <= 0:
        return [row for row in rows if not row.get("is_reply")]
    reply_counts: dict[str, int] = {}
    limited: list[dict[str, Any]] = []
    for row in rows:
        if not row.get("is_reply"):
            limited.append(row)
            continue
        parent_key = str(row.get("parent_comment_id") or "__orphan_reply__")
        current = int(reply_counts.get(parent_key, 0))
        if current >= reply_limit:
            continue
        reply_counts[parent_key] = current + 1
        limited.append(row)
    return limited


def crawl_note_comments_via_mcp(
    note_meta: dict[str, Any],
    *,
    limit: int = 200,
    reply_limit: int = 10,
    scroll_speed: str = "normal",
    base_url: str = "",
) -> list[dict[str, Any]]:
    feed_id = str(note_meta.get("feed_id") or note_meta.get("note_id") or "")
    xsec_token = str(note_meta.get("xsec_token") or "")
    if not feed_id:
        raise RuntimeError("note is missing feed_id")
    if not xsec_token:
        raise RuntimeError(f"note {feed_id} is missing xsec_token; note-url mode requires a full Xiaohongshu URL with xsec_token")
    detail = get_feed_detail(
        feed_id,
        xsec_token,
        load_all_comments=True,
        comment_config={
            "click_more_replies": reply_limit > 0,
            "max_replies_threshold": 0,
            "max_comment_items": max(0, int(limit)),
            "scroll_speed": scroll_speed or "normal",
        },
        base_url=base_url,
    )
    note, comment_list = _detail_payload(detail)
    note_title = normalize_text(note.get("title") or note_meta.get("title") or note_meta.get("note_title") or "")
    note_url = str(note_meta.get("url") or note_meta.get("note_url") or _build_note_url(feed_id, xsec_token))
    normalized_meta = {**note_meta, "feed_id": feed_id, "note_id": feed_id, "url": note_url, "note_url": note_url}
    rows = _collect_comments(comment_list, normalized_meta, note_title)
    rows = apply_reply_limit(rows, reply_limit=reply_limit)
    return _merge_rows(rows, limit)


def crawl_notes_with_mcp(
    notes: list[dict[str, Any]],
    *,
    limit: int = 200,
    reply_limit: int = 10,
    scroll_speed: str = "normal",
    base_url: str = "",
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for note in notes:
        rows.extend(crawl_note_comments_via_mcp(note, limit=limit, reply_limit=reply_limit, scroll_speed=scroll_speed, base_url=base_url))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl Xiaohongshu note comments through xiaohongshu-mcp HTTP API")
    parser.add_argument("--candidate-file", default="")
    parser.add_argument("--note-url", action="append", default=[])
    parser.add_argument("--comment-limit", type=int, default=200)
    parser.add_argument("--reply-limit", type=int, default=10)
    parser.add_argument("--scroll-speed", choices=["slow", "normal", "fast"], default="normal")
    parser.add_argument("--mcp-base-url", default="")
    parser.add_argument("--save-dir", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    notes = load_notes(candidate_file=args.candidate_file, note_urls=args.note_url)
    rows = crawl_notes_with_mcp(
        notes=notes,
        limit=args.comment_limit,
        reply_limit=args.reply_limit,
        scroll_speed=args.scroll_speed,
        base_url=args.mcp_base_url,
    )
    rows = sanitize_rows(rows)
    if args.save_dir:
        save_dir = Path(args.save_dir).expanduser().resolve()
        save_dir.mkdir(parents=True, exist_ok=True)
        save_json(save_dir / "raw_comments.json", rows)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(f"rows={len(rows)}")


if __name__ == "__main__":
    main()
