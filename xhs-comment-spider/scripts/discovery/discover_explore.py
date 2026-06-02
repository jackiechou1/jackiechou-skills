#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import random
import re
import time
from pathlib import Path
from typing import Any

from scripts.shared._common import (
    DEFAULT_CDP_URL,
    EXPLORE_URL,
    as_int,
    ensure_dirs,
    extract_feed_id,
    extract_xsec_token,
    normalize_text,
    save_json,
)
from scripts.browser.browser_session import ensure_page_access, open_browser_session
from scripts.analysis.mining_core import classify_query, iter_unique, relevance_score, signal_density
from scripts.analysis.search_keyword_planner import expand_keywords

DISCOVERY_PACING_DEFAULTS = {
    "search_wait_min_ms": 2400,
    "search_wait_max_ms": 3800,
    "scroll_pause_min_ms": 1500,
    "scroll_pause_max_ms": 3000,
    "scroll_step_min_px": 850,
    "scroll_step_max_px": 1450,
    "open_note_wait_min_ms": 2200,
    "open_note_wait_max_ms": 3600,
    "after_open_scroll_wait_min_ms": 1200,
    "after_open_scroll_wait_max_ms": 2200,
    "between_notes_min_ms": 1800,
    "between_notes_max_ms": 4200,
    "between_queries_min_ms": 1600,
    "between_queries_max_ms": 3200,
}

CARD_SCAN_JS = r"""
() => {
  const anchors = Array.from(document.querySelectorAll('a[href*="/explore/"]'));
  const rows = [];
  const seen = new Set();
  function norm(href) {
    try { return new URL(href, location.href).href; } catch { return href || ''; }
  }
  for (const anchor of anchors) {
    const url = norm(anchor.getAttribute('href') || '');
    if (!url.includes('/explore/')) continue;
    if (seen.has(url)) continue;
    seen.add(url);
    const card = anchor.closest('article,section,li,[data-note-item],div') || anchor.parentElement || anchor;
    const rawText = ((card && card.innerText) || anchor.innerText || '').trim().replace(/\s+/g, ' ');
    if (!rawText) continue;
    const title = (anchor.getAttribute('title') || anchor.querySelector('img')?.alt || '').trim();
    rows.push({
      url,
      title,
      raw_text: rawText.slice(0, 500),
      source_rank: rows.length + 1,
    });
  }
  return rows;
}
"""

NOTE_SNAPSHOT_JS = r"""
() => {
  const meta = (selector) => document.querySelector(selector)?.content || '';
  const title = meta('meta[property="og:title"]') || document.querySelector('h1')?.innerText || document.title || '';
  const desc = meta('meta[property="og:description"]') || meta('meta[name="description"]') || '';
  const body = (document.body?.innerText || '').replace(/\s+/g, ' ').trim();
  const comments = [];
  const seen = new Set();
  const selectors = ['[class*="comment"]', '[class*="Comment"]', '[data-testid*="comment"]', 'div[data-e2e*="comment"]'];
  for (const selector of selectors) {
    const nodes = Array.from(document.querySelectorAll(selector));
    for (const node of nodes) {
      const raw = (node.innerText || '').replace(/\s+/g, ' ').trim();
      if (!raw || raw.length < 6 || raw.length > 220) continue;
      if (seen.has(raw)) continue;
      seen.add(raw);
      comments.push(raw.slice(0, 180));
      if (comments.length >= 12) break;
    }
    if (comments.length >= 12) break;
  }
  return {
    url: location.href,
    title: title.trim().slice(0, 160),
    desc: desc.trim().slice(0, 500),
    body_text: body.slice(0, 4000),
    comments,
  };
}
"""

SEARCH_SELECTORS = [
    "input[type='search']",
    "input[placeholder*='搜索']",
    "input[placeholder*='搜']",
    "input[aria-label*='搜索']",
]


def _resolve_pacing(pacing: dict[str, Any] | None) -> dict[str, int]:
    merged = dict(DISCOVERY_PACING_DEFAULTS)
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



def _split_card_text(raw_text: str, fallback_title: str = "") -> tuple[str, str]:
    text = normalize_text(raw_text)
    if not text:
        return fallback_title, ""
    lines = [normalize_text(part) for part in re.split(r"\s{2,}|\n+", raw_text) if normalize_text(part)]
    title = normalize_text(fallback_title) or (lines[0] if lines else text[:40])
    snippet = text
    if title and text.startswith(title):
        snippet = normalize_text(text[len(title) :])
    if not snippet:
        snippet = text[:180]
    return title[:120], snippet[:240]



def _parse_social_count(text: str, label: str) -> int:
    tokens = [token for token in re.split(r"\s+", normalize_text(text)) if token]
    for index, token in enumerate(tokens):
        if token == label or token.endswith(label) or token.startswith(label):
            for neighbor in (index + 1, index - 1):
                if 0 <= neighbor < len(tokens) and re.fullmatch(r"\d+(?:\.\d+)?[万亿]?", tokens[neighbor]):
                    return as_int(tokens[neighbor])
    patterns = [
        rf"{label}\s*(\d+(?:\.\d+)?[万亿]?)",
        rf"(\d+(?:\.\d+)?[万亿]?)\s*{label}",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return as_int(match.group(1))
    return 0



def _keyword_metrics(title: str, snippet: str, keywords: list[str]) -> dict[str, Any]:
    normalized_keywords = [normalize_text(keyword) for keyword in keywords if normalize_text(keyword)]
    if not normalized_keywords:
        return {"keyword_score": 0.0, "keyword_exact_hits": 0, "matched_keywords": []}

    merged = f"{normalize_text(title)} {normalize_text(snippet)}".strip().lower()
    matched_keywords: list[str] = []
    exact_hits = 0
    relevance_values: list[float] = []
    for keyword in normalized_keywords:
        keyword_lower = keyword.lower()
        relevance_values.append(relevance_score(title, snippet, keyword))
        if keyword_lower and keyword_lower in merged:
            exact_hits += 1
            matched_keywords.append(keyword)
    best_relevance = max(relevance_values) if relevance_values else 0.0
    coverage_bonus = min(0.25, len(matched_keywords) / max(len(normalized_keywords), 1))
    keyword_score = round(min(1.0, best_relevance * 0.8 + coverage_bonus), 3)
    return {
        "keyword_score": keyword_score,
        "keyword_exact_hits": exact_hits,
        "matched_keywords": matched_keywords[:6],
    }



def _shallow_score(title: str, snippet: str, topic: str, keywords: list[str]) -> tuple[int, list[str], dict[str, Any]]:
    primary_relevance = relevance_score(title, snippet, topic)
    keyword_metrics = _keyword_metrics(title, snippet, keywords)
    relevance_value = max(primary_relevance, float(keyword_metrics["keyword_score"]))
    hits = signal_density([title, snippet])
    question_bonus = 8 if any(token in f"{title} {snippet}" for token in ["?", "？", "求", "怎么办", "推荐"]) else 0
    keyword_bonus = min(20, keyword_metrics["keyword_exact_hits"] * 6)
    score = int(relevance_value * 60 + keyword_bonus + min(16, hits * 4) + question_bonus)
    reasons = []
    if primary_relevance >= 0.55:
        reasons.append("topic-relevant")
    if keyword_metrics["matched_keywords"]:
        reasons.append("keyword-match:" + ",".join(keyword_metrics["matched_keywords"][:3]))
    if hits:
        reasons.append(f"signal-hits:{hits}")
    if question_bonus:
        reasons.append("explicit-ask")
    return score, reasons, keyword_metrics



def normalize_card(raw: dict[str, Any], topic: str, keywords: list[str]) -> dict[str, Any] | None:
    url = normalize_text(raw.get("url") or "")
    if not url or "/explore/" not in url:
        return None
    title, snippet = _split_card_text(str(raw.get("raw_text") or ""), str(raw.get("title") or ""))
    feed_id = extract_feed_id(url)
    if not feed_id:
        return None
    score, reasons, keyword_metrics = _shallow_score(title, snippet, topic, keywords)
    text = f"{title} {snippet}"
    signal_hits = signal_density([title, snippet])
    return {
        "feed_id": feed_id,
        "xsec_token": extract_xsec_token(url),
        "url": url,
        "title": title,
        "snippet": snippet,
        "raw_text": normalize_text(raw.get("raw_text") or "")[:400],
        "likes": _parse_social_count(text, "赞"),
        "comments": _parse_social_count(text, "评论"),
        "favorites": _parse_social_count(text, "收藏"),
        "source_rank": int(raw.get("source_rank") or 0),
        "search_queries": [normalize_text(query) for query in raw.get("search_queries") or [] if normalize_text(query)],
        "shallow_score": score,
        "shallow_reasons": reasons,
        "keyword_score": keyword_metrics["keyword_score"],
        "keyword_exact_hits": keyword_metrics["keyword_exact_hits"],
        "matched_keywords": keyword_metrics["matched_keywords"],
        "signal_hint_hits": signal_hits,
    }



def _passes_candidate_filter(item: dict[str, Any]) -> bool:
    return bool(item.get("matched_keywords")) or float(item.get("keyword_score", 0)) >= 0.16 or int(item.get("signal_hint_hits", 0)) >= 2 or int(item.get("shallow_score", 0)) >= 18



def try_search_query(page: Any, query: str, pacing: dict[str, Any] | None = None) -> bool:
    query = normalize_text(query)
    if not query:
        return False
    pacing_cfg = _resolve_pacing(pacing)
    for selector in SEARCH_SELECTORS:
        locator = page.locator(selector)
        count = min(locator.count(), 4)
        for index in range(count):
            item = locator.nth(index)
            try:
                ensure_page_access(page)
                item.click(timeout=1500)
                item.fill("")
                item.fill(query)
                item.press("Enter")
                _page_pause(page, pacing_cfg, "search_wait_min_ms", "search_wait_max_ms")
                ensure_page_access(page)
                return True
            except Exception:
                continue
    return False



def collect_visible_cards(page: Any, scroll_rounds: int = 5, max_cards: int | None = None, pacing: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    pacing_cfg = _resolve_pacing(pacing)
    merged: dict[str, dict[str, Any]] = {}
    stagnant_rounds = 0
    for _ in range(max(1, scroll_rounds)):
        ensure_page_access(page)
        before_count = len(merged)
        rows = page.evaluate(CARD_SCAN_JS) or []
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                continue
            url = str(row.get("url") or "")
            if not url:
                continue
            merged.setdefault(url, row)
            if max_cards and len(merged) >= max_cards:
                return list(merged.values())[:max_cards]
        if len(merged) == before_count:
            stagnant_rounds += 1
        else:
            stagnant_rounds = 0
        if stagnant_rounds >= 2:
            break
        scroll_step = random.randint(int(pacing_cfg["scroll_step_min_px"]), int(pacing_cfg["scroll_step_max_px"]))
        page.mouse.wheel(0, scroll_step)
        _page_pause(page, pacing_cfg, "scroll_pause_min_ms", "scroll_pause_max_ms")
    rows = list(merged.values())
    return rows[:max_cards] if max_cards else rows



def _note_text_score(topic: str, title: str, desc: str, body_text: str, comments: list[str], keywords: list[str]) -> tuple[int, list[str], dict[str, Any]]:
    combined = f"{title} {desc} {body_text[:800]}"
    body_relevance = relevance_score(title + " " + desc, body_text, topic)
    keyword_metrics = _keyword_metrics(f"{title} {desc}", " ".join(comments[:8]) + " " + body_text[:1200], keywords)
    body_hits = signal_density([combined])
    comment_hits = signal_density(comments[:8])
    question_bonus = 6 if any(token in combined for token in ["?", "？", "求", "怎么办", "推荐", "避雷"]) else 0
    keyword_bonus = min(18, keyword_metrics["keyword_exact_hits"] * 5)
    score = int(max(body_relevance, float(keyword_metrics["keyword_score"])) * 55 + min(18, body_hits * 4) + min(16, comment_hits * 3) + keyword_bonus + question_bonus)
    reasons = []
    if body_relevance >= 0.5:
        reasons.append("note-text-relevant")
    if keyword_metrics["matched_keywords"]:
        reasons.append("note-keyword-match:" + ",".join(keyword_metrics["matched_keywords"][:3]))
    if body_hits:
        reasons.append(f"note-signal-hits:{body_hits}")
    if comment_hits:
        reasons.append(f"hot-comment-hits:{comment_hits}")
    if question_bonus:
        reasons.append("question-or-demand-language")
    return score, reasons, keyword_metrics



def deep_inspect_candidates(
    session: Any,
    topic: str,
    keywords: list[str],
    candidates: list[dict[str, Any]],
    inspect_top: int = 12,
    pacing: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    pacing_cfg = _resolve_pacing(pacing)
    enriched: list[dict[str, Any]] = []
    ranked = sorted(
        candidates,
        key=lambda row: (
            row.get("shallow_score", 0),
            row.get("keyword_score", 0),
            row.get("signal_hint_hits", 0),
        ),
        reverse=True,
    )[: inspect_top or len(candidates)]
    for index, row in enumerate(ranked):
        page = session.new_page()
        try:
            page.goto(row["url"], wait_until="domcontentloaded", timeout=45000)
            ensure_page_access(page)
            _page_pause(page, pacing_cfg, "open_note_wait_min_ms", "open_note_wait_max_ms")
            page.mouse.wheel(0, random.randint(int(pacing_cfg["scroll_step_min_px"]), int(pacing_cfg["scroll_step_max_px"])))
            _page_pause(page, pacing_cfg, "after_open_scroll_wait_min_ms", "after_open_scroll_wait_max_ms")
            ensure_page_access(page)
            snapshot = page.evaluate(NOTE_SNAPSHOT_JS) or {}
        except Exception:
            snapshot = {}
        finally:
            try:
                if not page.is_closed():
                    page.close()
            except Exception:
                pass
        title = normalize_text(snapshot.get("title") or row.get("title") or "")
        desc = normalize_text(snapshot.get("desc") or row.get("snippet") or "")
        body_text = normalize_text(snapshot.get("body_text") or "")
        comments = [normalize_text(value) for value in snapshot.get("comments") or [] if normalize_text(value)]
        deep_delta, deep_reasons, keyword_metrics = _note_text_score(topic, title, desc, body_text, comments, keywords)
        enriched.append(
            {
                **row,
                "title": title or row.get("title") or "",
                "snippet": desc or row.get("snippet") or "",
                "content": body_text[:1000],
                "top_comments": comments[:8],
                "deep_score": row.get("shallow_score", 0) + deep_delta,
                "deep_reasons": deep_reasons,
                "deep_keyword_score": keyword_metrics["keyword_score"],
                "keyword_exact_hits": max(int(row.get("keyword_exact_hits", 0)), int(keyword_metrics["keyword_exact_hits"])),
                "matched_keywords": iter_unique(list(row.get("matched_keywords") or []) + list(keyword_metrics["matched_keywords"])),
                "signal_hint_hits": signal_density([title, desc, body_text] + comments[:8]),
            }
        )
        if index < len(ranked) - 1:
            time.sleep(_random_ms(pacing_cfg, "between_notes_min_ms", "between_notes_max_ms") / 1000)
    enriched.sort(
        key=lambda item: (
            item.get("deep_score", 0),
            item.get("deep_keyword_score", item.get("keyword_score", 0)),
            item.get("signal_hint_hits", 0),
        ),
        reverse=True,
    )
    return enriched



def render_discovery_markdown(discovery: dict[str, Any]) -> str:
    lines = [
        f"# Explore 候选笔记发现：{discovery.get('topic', '')}",
        f"查询类型：{discovery.get('query_type', '')}",
        f"关键词：{', '.join(discovery.get('keywords', []))}",
        f"实际搜索词：{', '.join(discovery.get('search_queries', []))}",
        f"搜索已触发：{discovery.get('search_applied', False)}",
        f"原始卡片数：{discovery.get('raw_card_count', 0)}",
        f"通过过滤候选数：{discovery.get('total_notes', 0)}",
        f"深筛候选数：{len(discovery.get('enriched', []))}",
        "",
        "## 深筛结果",
    ]
    for index, item in enumerate(discovery.get("enriched", []), 1):
        lines += [
            f"### {index}. {item.get('title', '')}",
            f"- URL: {item.get('url', '')}",
            f"- shallow_score: {item.get('shallow_score', 0)} | deep_score: {item.get('deep_score', 0)} | keyword_score: {item.get('deep_keyword_score', item.get('keyword_score', 0))} | signal_hint_hits: {item.get('signal_hint_hits', 0)}",
            f"- matched_keywords: {', '.join(item.get('matched_keywords', [])) or '无'}",
            f"- search_queries: {', '.join(item.get('search_queries', [])) or '无'}",
            f"- reasons: {', '.join(item.get('shallow_reasons', []) + item.get('deep_reasons', []))}",
            f"- snippet: {item.get('snippet', '')}",
        ]
        if item.get("top_comments"):
            lines.append("- 热评预览：")
            for comment in item["top_comments"][:4]:
                lines.append(f"  - {comment}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"



def _merge_raw_card(bucket: dict[str, dict[str, Any]], raw_card: dict[str, Any], search_query: str = "") -> None:
    url = str(raw_card.get("url") or "")
    if not url:
        return
    merged = bucket.setdefault(url, {**raw_card, "search_queries": []})
    if search_query and search_query not in merged.setdefault("search_queries", []):
        merged["search_queries"].append(search_query)
    if not merged.get("title") and raw_card.get("title"):
        merged["title"] = raw_card.get("title")
    if len(str(raw_card.get("raw_text") or "")) > len(str(merged.get("raw_text") or "")):
        merged["raw_text"] = raw_card.get("raw_text")
    if int(raw_card.get("source_rank") or 0) and (not int(merged.get("source_rank") or 0) or int(raw_card.get("source_rank") or 0) < int(merged.get("source_rank") or 0)):
        merged["source_rank"] = int(raw_card.get("source_rank") or 0)



def discover_explore(
    topic: str,
    keywords: list[str] | None = None,
    mode: str = "browser",
    login_mode: str = "auto",
    cdp_url: str = DEFAULT_CDP_URL,
    top: int = 12,
    inspect_top: int = 12,
    scroll_rounds: int = 5,
    max_cards: int = 40,
    keyword_limit: int = 12,
    search_limit: int | None = None,
    require_deep_discovery: bool = True,
    html_file: str = "",
    pacing: dict[str, Any] | None = None,
    allow_launch_browser: bool = True,
) -> dict[str, Any]:
    del mode  # reserved for future multi-source discovery
    ensure_dirs()
    topic = normalize_text(topic)
    resolved_keyword_limit = max(1, int(keyword_limit or 12))
    resolved_search_limit = max(1, int(search_limit or resolved_keyword_limit))
    final_keywords = iter_unique(keywords or expand_keywords(topic, limit=resolved_keyword_limit))[:resolved_keyword_limit]
    search_queries = final_keywords[:resolved_search_limit]
    pacing_cfg = _resolve_pacing(pacing)
    raw_cards_by_url: dict[str, dict[str, Any]] = {}
    search_results: list[dict[str, Any]] = []
    with open_browser_session(
        mode=login_mode,
        cdp_url=cdp_url,
        start_url=EXPLORE_URL if not html_file else None,
        allow_launch_browser=allow_launch_browser,
    ) as session:
        page = session.page
        if html_file:
            page.goto(Path(html_file).expanduser().resolve().as_uri(), wait_until="domcontentloaded")
            for card in collect_visible_cards(page, scroll_rounds=scroll_rounds, max_cards=max_cards, pacing=pacing_cfg):
                _merge_raw_card(raw_cards_by_url, card)
        else:
            any_search_applied = False
            if search_queries:
                for index, query in enumerate(search_queries):
                    applied = try_search_query(page, query, pacing=pacing_cfg)
                    any_search_applied = any_search_applied or applied
                    search_results.append({"query": query, "applied": applied})
                    for card in collect_visible_cards(page, scroll_rounds=scroll_rounds, max_cards=max_cards, pacing=pacing_cfg):
                        _merge_raw_card(raw_cards_by_url, card, search_query=query)
                    if index < len(search_queries) - 1:
                        time.sleep(_random_ms(pacing_cfg, "between_queries_min_ms", "between_queries_max_ms") / 1000)
            if not raw_cards_by_url:
                search_results.append({"query": topic, "applied": False, "fallback": True})
                for card in collect_visible_cards(page, scroll_rounds=scroll_rounds, max_cards=max_cards, pacing=pacing_cfg):
                    _merge_raw_card(raw_cards_by_url, card)
            search_applied = any_search_applied
        raw_cards = list(raw_cards_by_url.values())[:max_cards]
        normalized = [normalize_card(card, topic, final_keywords) for card in raw_cards]
        items = [row for row in normalized if row and _passes_candidate_filter(row)]
        items.sort(
            key=lambda item: (
                item.get("shallow_score", 0),
                item.get("keyword_score", 0),
                item.get("signal_hint_hits", 0),
                -item.get("source_rank", 0),
            ),
            reverse=True,
        )
        if require_deep_discovery:
            enriched = deep_inspect_candidates(session, topic, final_keywords, items, inspect_top=inspect_top, pacing=pacing_cfg)[:top]
        else:
            enriched = [
                {
                    **item,
                    "content": item.get("raw_text") or item.get("snippet") or "",
                    "top_comments": [],
                    "deep_score": item.get("shallow_score", 0),
                    "deep_keyword_score": item.get("keyword_score", 0),
                    "deep_reasons": ["deep-inspection-disabled"],
                }
                for item in items[:top]
            ]
        if html_file:
            search_applied = False
    return {
        "topic": topic,
        "query_type": classify_query(topic),
        "keywords": final_keywords,
        "search_queries": search_queries,
        "search_results": search_results,
        "source": "playwright-browser",
        "search_applied": search_applied,
        "raw_card_count": len(raw_cards),
        "total_notes": len(items),
        "detail_top": top,
        "inspect_top": inspect_top,
        "items": items,
        "enriched": enriched,
    }



def main() -> None:
    parser = argparse.ArgumentParser(description="Discover candidate Xiaohongshu notes from Explore with Playwright")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--keywords", default="")
    parser.add_argument("--mode", choices=["browser"], default="browser")
    parser.add_argument("--login-mode", choices=["auto", "cdp", "playwright-system", "playwright-bundled"], default="auto")
    parser.add_argument("--cdp-url", default=DEFAULT_CDP_URL)
    parser.add_argument("--top", type=int, default=12)
    parser.add_argument("--inspect-top", type=int, default=12)
    parser.add_argument("--scroll-rounds", type=int, default=5)
    parser.add_argument("--max-cards", type=int, default=40)
    parser.add_argument("--keyword-limit", type=int, default=12)
    parser.add_argument("--search-limit", type=int, default=12)
    parser.add_argument("--save-dir", default="")
    parser.add_argument("--html-file", default="")
    parser.add_argument("--no-deep-discovery", action="store_true")
    parser.add_argument("--no-browser-autostart", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    keyword_list = [normalize_text(value) for value in args.keywords.split(",") if normalize_text(value)]
    result = discover_explore(
        topic=args.topic,
        keywords=keyword_list or None,
        mode=args.mode,
        login_mode=args.login_mode,
        cdp_url=args.cdp_url,
        top=args.top,
        inspect_top=args.inspect_top,
        scroll_rounds=args.scroll_rounds,
        max_cards=args.max_cards,
        keyword_limit=args.keyword_limit,
        search_limit=args.search_limit,
        require_deep_discovery=not args.no_deep_discovery,
        html_file=args.html_file,
        allow_launch_browser=not args.no_browser_autostart,
    )
    if args.save_dir:
        save_dir = Path(args.save_dir).expanduser().resolve()
        save_dir.mkdir(parents=True, exist_ok=True)
        save_json(save_dir / "candidate_notes.json", result)
        (save_dir / "candidate_notes.md").write_text(render_discovery_markdown(result), encoding="utf-8")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_discovery_markdown(result))


if __name__ == "__main__":
    main()
