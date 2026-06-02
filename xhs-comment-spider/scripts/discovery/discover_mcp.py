#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.analysis.mining_core import classify_query, iter_unique, relevance_score, signal_density
from scripts.analysis.search_keyword_planner import expand_keywords, extract_title_refined_keyword_details, first_round_search_limit
from scripts.shared._common import as_int, normalize_text, save_json, warn
from scripts.shared.xhs_mcp_client import get_feed_detail, search_feeds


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
    merged = f"{title} {snippet}"
    question_bonus = 8 if any(token in merged for token in ["?", "求", "怎么", "推荐"]) else 0
    keyword_bonus = min(20, keyword_metrics["keyword_exact_hits"] * 6)
    score = int(relevance_value * 60 + keyword_bonus + min(16, hits * 4) + question_bonus)
    reasons: list[str] = []
    if primary_relevance >= 0.55:
        reasons.append("topic-relevant")
    if keyword_metrics["matched_keywords"]:
        reasons.append("keyword-match:" + ",".join(keyword_metrics["matched_keywords"][:3]))
    if hits:
        reasons.append(f"signal-hits:{hits}")
    if question_bonus:
        reasons.append("explicit-ask")
    return score, reasons, keyword_metrics


def _note_text_score(topic: str, title: str, desc: str, body_text: str, comments: list[str], keywords: list[str]) -> tuple[int, list[str], dict[str, Any]]:
    combined = f"{title} {desc} {body_text[:800]}"
    body_relevance = relevance_score(title + " " + desc, body_text, topic)
    keyword_metrics = _keyword_metrics(f"{title} {desc}", " ".join(comments[:8]) + " " + body_text[:1200], keywords)
    body_hits = signal_density([combined])
    comment_hits = signal_density(comments[:8])
    question_bonus = 6 if any(token in combined for token in ["?", "求", "怎么", "推荐", "避雷"]) else 0
    keyword_bonus = min(18, keyword_metrics["keyword_exact_hits"] * 5)
    score = int(max(body_relevance, float(keyword_metrics["keyword_score"])) * 55 + min(18, body_hits * 4) + min(16, comment_hits * 3) + keyword_bonus + question_bonus)
    reasons: list[str] = []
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


def _passes_candidate_filter(item: dict[str, Any]) -> bool:
    return bool(item.get("matched_keywords")) or float(item.get("keyword_score", 0)) >= 0.16 or int(item.get("signal_hint_hits", 0)) >= 2 or int(item.get("shallow_score", 0)) >= 18


def _build_note_url(feed_id: str, xsec_token: str) -> str:
    if not feed_id:
        return ""
    if xsec_token:
        return f"https://www.xiaohongshu.com/explore/{feed_id}?xsec_token={xsec_token}"
    return f"https://www.xiaohongshu.com/explore/{feed_id}"


def _normalize_feed(raw_feed: dict[str, Any], topic: str, keywords: list[str], source_rank: int, search_query: str) -> dict[str, Any] | None:
    feed_id = str(raw_feed.get("id") or "")
    xsec_token = str(raw_feed.get("xsecToken") or "")
    note_card = raw_feed.get("noteCard") if isinstance(raw_feed.get("noteCard"), dict) else {}
    interact = note_card.get("interactInfo") if isinstance(note_card.get("interactInfo"), dict) else {}
    title = normalize_text(note_card.get("displayTitle") or "")
    snippet = normalize_text(note_card.get("displayTitle") or "")
    if not feed_id or not title:
        return None
    shallow_score, reasons, keyword_metrics = _shallow_score(title, snippet, topic, keywords)
    signal_hits = signal_density([title, snippet])
    return {
        "feed_id": feed_id,
        "xsec_token": xsec_token,
        "url": _build_note_url(feed_id, xsec_token),
        "title": title,
        "snippet": snippet,
        "raw_text": title[:400],
        "likes": as_int(interact.get("likedCount")),
        "comments": as_int(interact.get("commentCount")),
        "favorites": as_int(interact.get("collectedCount")),
        "source_rank": source_rank,
        "search_queries": [search_query] if search_query else [],
        "shallow_score": shallow_score,
        "shallow_reasons": reasons,
        "keyword_score": keyword_metrics["keyword_score"],
        "keyword_exact_hits": keyword_metrics["keyword_exact_hits"],
        "matched_keywords": keyword_metrics["matched_keywords"],
        "signal_hint_hits": signal_hits,
    }


def _feed_title(raw_feed: dict[str, Any]) -> str:
    note_card = raw_feed.get("noteCard") if isinstance(raw_feed.get("noteCard"), dict) else {}
    return normalize_text(note_card.get("displayTitle") or "")


def _merge_candidate(bucket: dict[str, dict[str, Any]], row: dict[str, Any], search_query: str) -> None:
    key = str(row.get("feed_id") or row.get("url") or "")
    if not key:
        return
    current = bucket.setdefault(key, {**row, "search_queries": []})
    if search_query and search_query not in current["search_queries"]:
        current["search_queries"].append(search_query)
    current["source_rank"] = min(int(current.get("source_rank") or 0), int(row.get("source_rank") or 0)) if current.get("source_rank") else int(row.get("source_rank") or 0)
    for name in ["title", "snippet", "url", "xsec_token"]:
        if not current.get(name) and row.get(name):
            current[name] = row.get(name)
    for name in ["likes", "comments", "favorites", "shallow_score", "keyword_score", "keyword_exact_hits", "signal_hint_hits"]:
        current[name] = max(int(current.get(name) or 0), int(row.get(name) or 0)) if name not in {"keyword_score"} else max(float(current.get(name) or 0), float(row.get(name) or 0))
    current["matched_keywords"] = iter_unique(list(current.get("matched_keywords") or []) + list(row.get("matched_keywords") or []))
    current["shallow_reasons"] = iter_unique(list(current.get("shallow_reasons") or []) + list(row.get("shallow_reasons") or []))


def _extract_detail_payload(detail: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    payload = detail.get("data") if isinstance(detail.get("data"), dict) else detail
    note = payload.get("note") if isinstance(payload.get("note"), dict) else {}
    comments = payload.get("comments") if isinstance(payload.get("comments"), dict) else {}
    comment_list = comments.get("list") if isinstance(comments.get("list"), list) else []
    return note, [item for item in comment_list if isinstance(item, dict)]


def deep_inspect_candidates(
    topic: str,
    keywords: list[str],
    candidates: list[dict[str, Any]],
    *,
    inspect_top: int = 12,
    base_url: str = "",
) -> list[dict[str, Any]]:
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
    for row in ranked:
        if not row.get("feed_id") or not row.get("xsec_token"):
            continue
        try:
            detail = get_feed_detail(str(row["feed_id"]), str(row["xsec_token"]), load_all_comments=False, base_url=base_url)
        except Exception as exc:
            warn(f"deep inspect skipped for feed_id={row.get('feed_id')}: {exc}")
            enriched.append(
                {
                    **row,
                    "content": row.get("raw_text") or row.get("snippet") or "",
                    "top_comments": [],
                    "deep_score": row.get("shallow_score", 0),
                    "deep_keyword_score": row.get("keyword_score", 0),
                    "deep_reasons": ["deep-inspection-failed"],
                    "deep_inspection_error": str(exc)[:240],
                }
            )
            continue
        note, comment_list = _extract_detail_payload(detail)
        title = normalize_text(note.get("title") or row.get("title") or "")
        desc = normalize_text(note.get("desc") or row.get("snippet") or "")
        comments = [normalize_text(item.get("content") or "") for item in comment_list if normalize_text(item.get("content") or "")]
        deep_delta, deep_reasons, keyword_metrics = _note_text_score(topic, title, desc, desc, comments, keywords)
        enriched.append(
            {
                **row,
                "title": title or row.get("title") or "",
                "snippet": desc or row.get("snippet") or "",
                "content": desc[:1000],
                "top_comments": comments[:8],
                "deep_score": row.get("shallow_score", 0) + deep_delta,
                "deep_reasons": deep_reasons,
                "deep_keyword_score": keyword_metrics["keyword_score"],
                "keyword_exact_hits": max(int(row.get("keyword_exact_hits", 0)), int(keyword_metrics["keyword_exact_hits"])),
                "matched_keywords": iter_unique(list(row.get("matched_keywords") or []) + list(keyword_metrics["matched_keywords"])),
                "signal_hint_hits": signal_density([title, desc] + comments[:8]),
            }
        )
    enriched.sort(
        key=lambda item: (
            item.get("deep_score", 0),
            item.get("deep_keyword_score", item.get("keyword_score", 0)),
            item.get("signal_hint_hits", 0),
        ),
        reverse=True,
    )
    return enriched


def discover_mcp(
    topic: str,
    *,
    keywords: list[str] | None = None,
    top: int = 12,
    inspect_top: int = 12,
    max_cards: int = 40,
    keyword_limit: int = 12,
    search_limit: int | None = None,
    require_deep_discovery: bool = True,
    base_url: str = "",
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    topic = normalize_text(topic)
    resolved_keyword_limit = max(1, int(keyword_limit or 12))
    resolved_search_limit = max(1, int(search_limit or resolved_keyword_limit))
    base_keywords = iter_unique(keywords or expand_keywords(topic, limit=resolved_keyword_limit, config=config))[:resolved_keyword_limit]
    initial_limit = first_round_search_limit(config=config, search_limit=resolved_search_limit)
    initial_search_queries = base_keywords[:initial_limit]
    raw_cards_by_id: dict[str, dict[str, Any]] = {}
    search_results: list[dict[str, Any]] = []

    title_candidates: list[str] = []
    searched_queries: list[str] = []
    for query in initial_search_queries or [topic]:
        data = search_feeds(query, base_url=base_url)
        feeds = data.get("feeds") if isinstance(data.get("feeds"), list) else []
        searched_queries.append(query)
        search_results.append({"query": query, "query_stage": "base", "applied": True, "count": len(feeds)})
        title_candidates.extend([_feed_title(feed) for feed in feeds if isinstance(feed, dict) and _feed_title(feed)])
        for index, raw_feed in enumerate(feeds[:max_cards], 1):
            if not isinstance(raw_feed, dict):
                continue
            row = _normalize_feed(raw_feed, topic, base_keywords, source_rank=index, search_query=query)
            if not row:
                continue
            _merge_candidate(raw_cards_by_id, row, query)

    refined_keyword_details = extract_title_refined_keyword_details(
        topic,
        title_candidates,
        existing_keywords=base_keywords,
        limit=int((((config or {}).get("discovery") or {}).get("keyword_derivation") or {}).get("title_refinement_limit", 6) or 6),
        config=config,
    )
    refined_keywords = [str(item.get("keyword") or "") for item in refined_keyword_details if normalize_text(item.get("keyword") or "")]
    final_keywords = iter_unique(initial_search_queries + refined_keywords + base_keywords)[:resolved_keyword_limit]
    search_queries = final_keywords[:resolved_search_limit]
    for query in search_queries:
        if query in searched_queries:
            continue
        data = search_feeds(query, base_url=base_url)
        feeds = data.get("feeds") if isinstance(data.get("feeds"), list) else []
        stage = "refined" if query in refined_keywords else "planned"
        search_results.append({"query": query, "query_stage": stage, "applied": True, "count": len(feeds)})
        for index, raw_feed in enumerate(feeds[:max_cards], 1):
            if not isinstance(raw_feed, dict):
                continue
            row = _normalize_feed(raw_feed, topic, final_keywords, source_rank=index, search_query=query)
            if not row:
                continue
            _merge_candidate(raw_cards_by_id, row, query)
    raw_cards = list(raw_cards_by_id.values())
    items = [row for row in raw_cards if _passes_candidate_filter(row)]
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
        enriched = deep_inspect_candidates(topic, final_keywords, items, inspect_top=inspect_top, base_url=base_url)[:top]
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
    return {
        "topic": topic,
        "query_type": classify_query(topic),
        "seed_keywords": base_keywords,
        "refined_keywords": refined_keywords,
        "refined_keyword_details": refined_keyword_details,
        "keywords": final_keywords,
        "initial_search_queries": initial_search_queries,
        "search_queries": search_queries,
        "search_results": search_results,
        "source": "xiaohongshu-mcp-http",
        "search_applied": bool(search_results),
        "raw_card_count": len(raw_cards),
        "total_notes": len(items),
        "detail_top": top,
        "inspect_top": inspect_top,
        "items": items,
        "enriched": enriched,
    }


def render_discovery_markdown(discovery: dict[str, Any]) -> str:
    lines = [
        f"# Candidate Notes: {discovery.get('topic', '')}",
        f"query_type: {discovery.get('query_type', '')}",
        f"seed_keywords: {', '.join(discovery.get('seed_keywords', []))}",
        f"refined_keywords: {', '.join(discovery.get('refined_keywords', []))}",
        f"refined_keyword_details: {json.dumps(discovery.get('refined_keyword_details', []), ensure_ascii=False)}",
        f"keywords: {', '.join(discovery.get('keywords', []))}",
        f"initial_search_queries: {', '.join(discovery.get('initial_search_queries', []))}",
        f"search_queries: {', '.join(discovery.get('search_queries', []))}",
        f"search_applied: {discovery.get('search_applied', False)}",
        f"raw_card_count: {discovery.get('raw_card_count', 0)}",
        f"filtered_candidate_count: {discovery.get('total_notes', 0)}",
        f"deep_candidate_count: {len(discovery.get('enriched', []))}",
        "",
        "## Deep Results",
    ]
    for index, item in enumerate(discovery.get("enriched", []), 1):
        lines += [
            f"### {index}. {item.get('title', '')}",
            f"- URL: {item.get('url', '')}",
            f"- shallow_score: {item.get('shallow_score', 0)} | deep_score: {item.get('deep_score', 0)} | keyword_score: {item.get('deep_keyword_score', item.get('keyword_score', 0))} | signal_hint_hits: {item.get('signal_hint_hits', 0)}",
            f"- matched_keywords: {', '.join(item.get('matched_keywords', [])) or 'none'}",
            f"- search_queries: {', '.join(item.get('search_queries', [])) or 'none'}",
            f"- reasons: {', '.join(item.get('shallow_reasons', []) + item.get('deep_reasons', []))}",
            f"- snippet: {item.get('snippet', '')}",
        ]
        for comment in item.get("top_comments", [])[:4]:
            lines.append(f"- hot_comment: {comment}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Discover candidate Xiaohongshu notes via xiaohongshu-mcp HTTP API")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--keywords", default="")
    parser.add_argument("--top", type=int, default=12)
    parser.add_argument("--inspect-top", type=int, default=12)
    parser.add_argument("--max-cards", type=int, default=40)
    parser.add_argument("--keyword-limit", type=int, default=12)
    parser.add_argument("--search-limit", type=int, default=12)
    parser.add_argument("--mcp-base-url", default="")
    parser.add_argument("--save-dir", default="")
    parser.add_argument("--no-deep-discovery", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    keyword_list = [normalize_text(value) for value in args.keywords.split(",") if normalize_text(value)]
    result = discover_mcp(
        topic=args.topic,
        keywords=keyword_list or None,
        top=args.top,
        inspect_top=args.inspect_top,
        max_cards=args.max_cards,
        keyword_limit=args.keyword_limit,
        search_limit=args.search_limit,
        require_deep_discovery=not args.no_deep_discovery,
        base_url=args.mcp_base_url,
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
