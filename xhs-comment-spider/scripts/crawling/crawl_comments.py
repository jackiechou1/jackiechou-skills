#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import random
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from scripts.shared._common import (
    DEFAULT_CDP_URL,
    as_int,
    ensure_dirs,
    extract_feed_id,
    normalize_text,
    save_json,
    sha8,
)
from scripts.browser.browser_session import ensure_page_access, open_browser_session
from scripts.analysis.mining_core import normalize_row
from scripts.analysis.privacy_guard import sanitize_rows

CRAWL_PACING_DEFAULTS = {
    "page_settle_min_ms": 2200,
    "page_settle_max_ms": 3600,
    "scroll_pause_min_ms": 1400,
    "scroll_pause_max_ms": 2800,
    "scroll_step_min_px": 650,
    "scroll_step_max_px": 1200,
    "between_notes_min_ms": 2500,
    "between_notes_max_ms": 5000,
}

DOM_COMMENT_JS = r"""
() => {
  const rows = [];
  const seen = new Set();
  const selectors = ['[class*="comment"]', '[class*="Comment"]', '[data-testid*="comment"]', 'div[data-e2e*="comment"]'];
  for (const selector of selectors) {
    const nodes = Array.from(document.querySelectorAll(selector));
    for (const node of nodes) {
      const raw = (node.innerText || '').trim();
      if (!raw) continue;
      const compact = raw.replace(/\s+/g, ' ').trim();
      if (compact.length < 6 || compact.length > 260) continue;
      if (seen.has(compact)) continue;
      seen.add(compact);
      const lines = raw.split(/\n+/).map(v => v.trim()).filter(Boolean);
      let user = '';
      let content = '';
      if (lines.length >= 2) {
        user = lines[0].slice(0, 60);
        content = lines.slice(1).join(' ').replace(/\s+/g, ' ').trim();
      } else {
        content = compact;
      }
      const likeMatch = compact.match(/(\d+(?:\.\d+)?[万亿]?)\s*赞/);
      rows.push({
        user_name: user,
        content: content.slice(0, 180),
        like_count_text: likeMatch ? likeMatch[1] : '',
      });
      if (rows.length >= 150) break;
    }
    if (rows.length >= 150) break;
  }
  const title = document.querySelector('meta[property="og:title"]')?.content || document.querySelector('h1')?.innerText || document.title || '';
  return { rows, note_title: title.trim().slice(0, 160), page_url: location.href };
}
"""

COMMENT_URL_HINTS = ("comment", "reply", "subcomment", "sub_comment", "note/detail", "feed/detail")
REPLY_KEYS = ("subComments", "sub_comments", "replyComments", "replies", "children", "comments")


def _resolve_pacing(pacing: dict[str, Any] | None) -> dict[str, int]:
    merged = dict(CRAWL_PACING_DEFAULTS)
    for key, value in (pacing or {}).items():
        try:
            merged[key] = int(value)
        except Exception:
            continue
    return merged


def _random_ms(pacing: dict[str, int], min_key: str, max_key: str) -> int:
    low = max(0, int(pacing.get(min_key, 0)))
    high = max(low, int(pacing.get(max_key, low)))
    return random.randint(low, high)


def _page_pause(page: Any, pacing: dict[str, int], min_key: str, max_key: str) -> None:
    page.wait_for_timeout(_random_ms(pacing, min_key, max_key))


def _first_value(mapping: dict[str, Any], keys: Iterable[str]) -> Any:
    for key in keys:
        if key in mapping and mapping[key] not in (None, "", []):
            return mapping[key]
    return None


def _extract_user(node: dict[str, Any]) -> tuple[str, str]:
    user = _first_value(node, ["user", "userInfo", "user_info", "author", "owner"])
    if isinstance(user, dict):
        user_id = str(_first_value(user, ["userId", "user_id", "id", "uid"]) or "")
        user_name = normalize_text(_first_value(user, ["nickname", "name", "nick_name", "displayName"]) or "")
        return user_id, user_name
    user_id = str(_first_value(node, ["userId", "user_id", "uid"]) or "")
    user_name = normalize_text(_first_value(node, ["nickname", "user_name", "userName", "author_name"]) or "")
    return user_id, user_name


def _extract_comment_text(node: dict[str, Any]) -> str:
    value = _first_value(node, ["content", "text", "comment", "message", "desc", "note_content"])
    if isinstance(value, dict):
        value = _first_value(value, ["text", "content", "desc"])
    return normalize_text(value or "")


def _extract_time(node: dict[str, Any]) -> str:
    value = _first_value(node, ["create_time", "createTime", "time", "publish_time", "ctime"])
    if value is None:
        return ""
    return str(value)


def looks_like_comment(node: dict[str, Any]) -> bool:
    text = _extract_comment_text(node)
    if not text or len(text) < 4 or len(text) > 400:
        return False
    cid = str(_first_value(node, ["comment_id", "commentId", "id"]) or "")
    user_id, user_name = _extract_user(node)
    like_count = as_int(_first_value(node, ["like_count", "likeCount", "liked_count"]))
    return bool(cid or user_id or user_name or like_count)


class NetworkCommentCollector:
    def __init__(self, note_meta: dict[str, Any]) -> None:
        self.note_meta = note_meta
        self.rows: list[dict[str, Any]] = []
        self.seen: set[str] = set()

    def handle_response(self, response: Any) -> None:
        url = response.url.lower()
        if not any(token in url for token in COMMENT_URL_HINTS):
            return
        content_type = (response.headers or {}).get("content-type", "")
        if "json" not in content_type and ".json" not in url:
            return
        try:
            data = response.json()
        except Exception:
            return
        self.ingest(data)

    def ingest(self, payload: Any, parent_comment_id: str = "") -> None:
        if isinstance(payload, dict):
            if looks_like_comment(payload):
                row = self.normalize_comment(payload, parent_comment_id=parent_comment_id)
                if row:
                    self.add_row(row)
                    current_parent = row["comment_id"]
                else:
                    current_parent = parent_comment_id
            else:
                current_parent = parent_comment_id
            for key, value in payload.items():
                child_parent = current_parent if key in REPLY_KEYS else parent_comment_id
                self.ingest(value, parent_comment_id=child_parent)
        elif isinstance(payload, list):
            for item in payload:
                self.ingest(item, parent_comment_id=parent_comment_id)

    def normalize_comment(self, node: dict[str, Any], parent_comment_id: str = "") -> dict[str, Any] | None:
        content = _extract_comment_text(node)
        if not content:
            return None
        comment_id = str(_first_value(node, ["comment_id", "commentId", "id"]) or sha8(content))
        user_id, user_name = _extract_user(node)
        row = {
            "comment_id": comment_id,
            "parent_comment_id": parent_comment_id,
            "is_reply": bool(parent_comment_id),
            "user_id": user_id,
            "user_name": user_name,
            "note_id": str(self.note_meta.get("feed_id") or self.note_meta.get("note_id") or ""),
            "note_url": str(self.note_meta.get("url") or self.note_meta.get("note_url") or ""),
            "note_title": normalize_text(self.note_meta.get("title") or self.note_meta.get("note_title") or ""),
            "content": content,
            "published_at": _extract_time(node),
            "like_count": as_int(_first_value(node, ["like_count", "likeCount", "liked_count"])),
            "raw_comment": node,
        }
        return normalize_row(row)

    def add_row(self, row: dict[str, Any]) -> None:
        key = row.get("comment_id") or f"{row.get('user_id')}|{row.get('content')}"
        if key in self.seen:
            return
        self.seen.add(key)
        self.rows.append(row)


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
        results.append({"url": url, "feed_id": extract_feed_id(url), "title": "", "note_title": ""})
    return results


def collect_dom_comments(page: Any, note_meta: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
    try:
        snapshot = page.evaluate(DOM_COMMENT_JS) or {}
    except Exception:
        return normalize_text(note_meta.get("title") or note_meta.get("note_title") or ""), []
    title = normalize_text(snapshot.get("note_title") or note_meta.get("title") or note_meta.get("note_title") or "")
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(snapshot.get("rows") or []):
        if not isinstance(item, dict):
            continue
        content = normalize_text(item.get("content") or "")
        if len(content) < 4:
            continue
        user_name = normalize_text(item.get("user_name") or "")
        key = f"{user_name}|{content}"
        if key in seen:
            continue
        seen.add(key)
        rows.append(
            normalize_row(
                {
                    "comment_id": sha8(f"dom|{note_meta.get('feed_id') or note_meta.get('note_id')}|{index}|{content}"),
                    "parent_comment_id": "",
                    "is_reply": False,
                    "user_id": "",
                    "user_name": user_name,
                    "note_id": str(note_meta.get("feed_id") or note_meta.get("note_id") or ""),
                    "note_url": str(note_meta.get("url") or note_meta.get("note_url") or ""),
                    "note_title": title,
                    "content": content,
                    "published_at": "",
                    "like_count": as_int(item.get("like_count_text") or 0),
                    "raw_comment": item,
                }
            )
        )
    return title, rows


def _merge_rows(primary: list[dict[str, Any]], secondary: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    for bucket in (primary, secondary):
        for row in bucket:
            key = row.get("comment_id") or f"{row.get('user_id')}|{row.get('content')}"
            if key in seen:
                continue
            seen.add(key)
            merged.append(row)
            if len(merged) >= limit:
                return merged
    return merged


def apply_reply_limit(rows: list[dict[str, Any]], reply_limit: int) -> list[dict[str, Any]]:
    if reply_limit <= 0:
        return [row for row in rows if not row.get("is_reply")]
    reply_counts: dict[str, int] = defaultdict(int)
    limited: list[dict[str, Any]] = []
    for row in rows:
        if not row.get("is_reply"):
            limited.append(row)
            continue
        parent_key = str(row.get("parent_comment_id") or "__orphan_reply__")
        if reply_counts[parent_key] >= reply_limit:
            continue
        reply_counts[parent_key] += 1
        limited.append(row)
    return limited


def crawl_note_comments(
    session: Any,
    note_meta: dict[str, Any],
    limit: int = 200,
    scroll_rounds: int = 10,
    scroll_speed: str = "normal",
    reply_limit: int = 10,
    pacing: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    page = session.new_page()
    collector = NetworkCommentCollector(note_meta)
    page.on("response", collector.handle_response)
    pacing_cfg = _resolve_pacing(pacing)
    speed_scale = 1.25 if scroll_speed == "fast" else 0.85 if scroll_speed == "slow" else 1.0
    try:
        page.goto(str(note_meta.get("url") or note_meta.get("note_url") or ""), wait_until="domcontentloaded", timeout=45000)
        ensure_page_access(page)
        _page_pause(page, pacing_cfg, "page_settle_min_ms", "page_settle_max_ms")
        for _ in range(max(1, scroll_rounds)):
            ensure_page_access(page)
            base_step = random.randint(int(pacing_cfg["scroll_step_min_px"]), int(pacing_cfg["scroll_step_max_px"]))
            step = max(320, int(base_step * speed_scale))
            page.mouse.wheel(0, step)
            _page_pause(page, pacing_cfg, "scroll_pause_min_ms", "scroll_pause_max_ms")
            if len(collector.rows) >= limit:
                break
        ensure_page_access(page)
        _page_pause(page, pacing_cfg, "scroll_pause_min_ms", "scroll_pause_max_ms")
        note_title, dom_rows = collect_dom_comments(page, note_meta)
    finally:
        try:
            if not page.is_closed():
                page.close()
        except Exception:
            pass
    if note_title:
        note_meta = dict(note_meta)
        note_meta["title"] = note_title
        note_meta["note_title"] = note_title
        for row in collector.rows:
            row["note_title"] = note_title
        for row in dom_rows:
            row["note_title"] = note_title
    merged = _merge_rows(collector.rows, dom_rows, limit)
    return apply_reply_limit(merged, reply_limit=reply_limit)[:limit]


def crawl_notes_with_playwright(
    notes: list[dict[str, Any]],
    limit: int = 200,
    scroll_rounds: int = 10,
    scroll_speed: str = "normal",
    reply_limit: int = 10,
    pacing: dict[str, Any] | None = None,
    login_mode: str = "auto",
    cdp_url: str = DEFAULT_CDP_URL,
    allow_launch_browser: bool = True,
) -> list[dict[str, Any]]:
    if not notes:
        return []
    ensure_dirs()
    rows: list[dict[str, Any]] = []
    pacing_cfg = _resolve_pacing(pacing)
    with open_browser_session(mode=login_mode, cdp_url=cdp_url, allow_launch_browser=allow_launch_browser) as session:
        for index, note in enumerate(notes):
            note_rows = crawl_note_comments(
                session,
                note,
                limit=limit,
                scroll_rounds=scroll_rounds,
                scroll_speed=scroll_speed,
                reply_limit=reply_limit,
                pacing=pacing_cfg,
            )
            rows.extend(note_rows)
            if index < len(notes) - 1:
                time.sleep(_random_ms(pacing_cfg, "between_notes_min_ms", "between_notes_max_ms") / 1000)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl Xiaohongshu note comments with Playwright only")
    parser.add_argument("--candidate-file", default="")
    parser.add_argument("--note-url", action="append", default=[])
    parser.add_argument("--login-mode", choices=["auto", "cdp", "playwright-system", "playwright-bundled"], default="auto")
    parser.add_argument("--cdp-url", default=DEFAULT_CDP_URL)
    parser.add_argument("--comment-limit", type=int, default=200)
    parser.add_argument("--scroll-rounds", type=int, default=10)
    parser.add_argument("--scroll-speed", choices=["slow", "normal", "fast"], default="normal")
    parser.add_argument("--reply-limit", type=int, default=10)
    parser.add_argument("--no-browser-autostart", action="store_true")
    parser.add_argument("--save-dir", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    notes = load_notes(candidate_file=args.candidate_file, note_urls=args.note_url)
    rows = crawl_notes_with_playwright(
        notes=notes,
        limit=args.comment_limit,
        scroll_rounds=args.scroll_rounds,
        scroll_speed=args.scroll_speed,
        reply_limit=args.reply_limit,
        login_mode=args.login_mode,
        cdp_url=args.cdp_url,
        allow_launch_browser=not args.no_browser_autostart,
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
