#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import random
import shutil
import time
from pathlib import Path
from typing import Any

from scripts.shared._common import MCP_BASE_URL, ensure_dirs, extract_feed_id, extract_xsec_token, normalize_text, save_json
from scripts.analysis.cluster_signals import cluster_signals, write_cluster_outputs
from scripts.runtime.config_center import load_effective_config, save_effective_config
from scripts.crawling.crawl_comments import crawl_notes_with_playwright
from scripts.crawling.crawl_comments_mcp import crawl_note_comments_via_mcp
from scripts.discovery.discover_explore import discover_explore
from scripts.discovery.discover_mcp import discover_mcp, render_discovery_markdown
from scripts.analysis.evaluate_results import evaluate_run
from scripts.analysis.mining_core import make_run_dir, render_outputs, run_mining
from scripts.analysis.search_keyword_planner import expand_keywords
from scripts.analysis.privacy_guard import sanitize_artifacts, sanitize_rows
from scripts.runtime.run_state import (
    checkpoint_path,
    load_state,
    mark_note_status,
    merge_checkpoint_rows,
    note_key,
    pending_notes,
    register_notes,
    save_state,
    set_artifact,
    set_metric,
    update_stage,
)
from scripts.runtime.start_mcp import start_mcp_service
from scripts.runtime.status import collect_status
from scripts.reporting.user_insight_adapter import generate_user_insight_bundle


RETRYABLE_FAILURE_CATEGORIES = {"timeout", "network", "browser_closed", "selector_or_parse", "unknown"}
LEAN_KEEP_FILES = {
    "filtered_comment.json",
    "signal_comments.csv",
    "final-user-insight-report.md",
}
LEAN_REMOVE_FILES = {
    "candidate_notes.json",
    "candidate_notes.md",
    "cross_notes_insights.md",
    "cross_note_clusters.json",
    "effective_config.json",
    "evaluation_report.json",
    "evaluation_report.md",
    "funnel_metrics.json",
    "handoff_checklist.md",
    "manifest.json",
    "per_note_report.md",
    "persona_report.md",
    "planned_keywords.json",
    "privacy_audit.json",
    "report_bundle.md",
    "raw_comments.json",
    "run_state.json",
    "signal_summary.json",
    "true_demand_comments.csv",
    "user_insight_report.md",
}
LEAN_REMOVE_DIRS = {"checkpoints"}

FETCH_MODE_AUTO = "auto"
FETCH_MODE_MCP = "mcp"
FETCH_MODE_PLAYWRIGHT = "playwright"



def _note_rows_from_urls(urls: list[str]) -> list[dict[str, Any]]:
    rows = []
    for index, url in enumerate(urls, 1):
        rows.append(
            {
                "url": url,
                "feed_id": extract_feed_id(url),
                "xsec_token": extract_xsec_token(url),
                "title": f"指定笔记 {index}",
                "note_title": f"指定笔记 {index}",
                "shallow_score": 0,
                "deep_score": 0,
            }
        )
    return rows



def _save_raw_rows(path: Path, rows: list[dict[str, Any]], privacy_cfg: dict[str, Any] | None = None) -> Path:
    safe_rows = sanitize_rows(rows, config=privacy_cfg) if privacy_cfg else rows
    return save_json(path, safe_rows)



def _load_comments_file(source: Path) -> list[dict[str, Any]]:
    if source.suffix.lower() == ".json":
        data = json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("comments json must be a list")
        return data
    if source.suffix.lower() == ".csv":
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))
    raise ValueError("comments file only supports .json or .csv")



def _merge_rows_by_key(*buckets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    for bucket in buckets:
        for row in bucket:
            key = str(row.get("comment_id") or f"{row.get('note_id')}|{row.get('content')}")
            if key in seen:
                continue
            seen.add(key)
            merged.append(row)
    return merged



def _load_existing_raw_rows(run_dir: Path) -> list[dict[str, Any]]:
    path = run_dir / "raw_comments.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []



def _classify_crawl_failure(exc: Exception) -> str:
    text = normalize_text(str(exc)).lower()
    if any(token in text for token in ["扫码登录", "login", "not logged in", "log in", "手机号登录"]):
        return "login_required"
    if any(token in text for token in ["captcha", "风控", "安全验证", "验证"]):
        return "anti_bot"
    if "timeout" in text or "timed out" in text:
        return "timeout"
    if any(token in text for token in ["net::", "network", "connection", "econn", "socket", "dns"]):
        return "network"
    if any(token in text for token in ["target page, context or browser has been closed", "browser has been closed", "context closed", "page crashed"]):
        return "browser_closed"
    if any(token in text for token in ["selector", "evaluate", "execution context was destroyed"]):
        return "selector_or_parse"
    return "unknown"



def _retry_backoff_seconds(attempt_number: int, category: str) -> int:
    base = 2 if category in {"timeout", "network"} else 1
    return min(8, base * (2 ** max(0, attempt_number - 1)))



def _resolve_online_fetch_mode(args: argparse.Namespace, cfg: dict[str, Any]) -> str:
    runtime_cfg = cfg.get("runtime") or {}
    status = collect_status(cdp_url=args.cdp_url, mcp_base_url=args.mcp_base_url)
    enforce_ready = bool(runtime_cfg.get("ensure_login", True))
    route_mode = "specified-note" if args.note_url else "topic"

    wants_mcp = args.fetch_mode in {FETCH_MODE_AUTO, FETCH_MODE_MCP}
    needs_restart = bool(status.get("mcp_running") and not status.get("xhs_logged_in_mcp") and status.get("cookies_json_valid"))
    can_boot_mcp = bool(status.get("mcp_binary_installed") and (not status.get("mcp_running") or needs_restart))
    if wants_mcp and not status.get("mcp_comment_crawl_route_available") and can_boot_mcp:
        start_mcp_service(base_url=args.mcp_base_url, raise_on_failure=False, restart_if_running=needs_restart)
        status = collect_status(cdp_url=args.cdp_url, mcp_base_url=args.mcp_base_url)

    mcp_ready = bool(status.get("mcp_comment_crawl_route_available"))
    playwright_ready = bool(status.get("playwright_comment_crawl_route_available"))
    browser_ready = bool(status.get("browser_discovery_route_available"))
    playwright_ready = playwright_ready and (route_mode == "specified-note" or browser_ready)

    if args.fetch_mode == FETCH_MODE_AUTO:
        if mcp_ready:
            return FETCH_MODE_MCP
        if playwright_ready:
            return FETCH_MODE_PLAYWRIGHT
        if not enforce_ready:
            return FETCH_MODE_MCP
    elif args.fetch_mode == FETCH_MODE_MCP and mcp_ready:
        return FETCH_MODE_MCP
    elif args.fetch_mode == FETCH_MODE_PLAYWRIGHT and playwright_ready:
        return FETCH_MODE_PLAYWRIGHT
    elif not enforce_ready:
        return args.fetch_mode

    blockers = list(status.get("blockers") or [])
    next_actions = list(status.get("next_actions") or [])
    if args.fetch_mode == FETCH_MODE_MCP:
        blockers = blockers or ["mcp_route_unavailable"]
        next_actions = next_actions or [f"verify {args.mcp_base_url}/health and login status"]
    elif args.fetch_mode == FETCH_MODE_PLAYWRIGHT:
        blockers = blockers or ["playwright_route_unavailable"]
        next_actions = next_actions or [f"verify browser login state or CDP endpoint {args.cdp_url}"]
    else:
        if not mcp_ready:
            blockers.append("mcp_route_unavailable")
            next_actions.append(f"verify {args.mcp_base_url}/health and login status")
        if not playwright_ready:
            blockers.append("playwright_route_unavailable")
            next_actions.append(f"verify browser login state or CDP endpoint {args.cdp_url}")
    raise RuntimeError(
        "online route not ready: "
        f"fetch_mode={args.fetch_mode}; blockers={', '.join(dict.fromkeys(blockers)) or 'unknown'}; "
        f"next_actions={'; '.join(dict.fromkeys(next_actions)) or 'run scripts/status.py --json'}"
    )



def _reporting_output_mode(cfg: dict[str, Any]) -> str:
    mode = normalize_text(str((cfg.get("reporting") or {}).get("output_mode", "lean"))).lower()
    return mode if mode in {"lean", "full"} else "lean"


def _prune_run_outputs(run_dir: Path, cfg: dict[str, Any]) -> None:
    if _reporting_output_mode(cfg) != "lean":
        return
    for name in LEAN_REMOVE_FILES:
        path = run_dir / name
        if path.exists():
            path.unlink()
    for name in LEAN_REMOVE_DIRS:
        path = run_dir / name
        if path.exists():
            shutil.rmtree(path)


def build_report_bundle(output_dir: Path, cfg: dict[str, Any]) -> Path:
    signal_summary = json.loads((output_dir / "signal_summary.json").read_text(encoding="utf-8")) if (output_dir / "signal_summary.json").exists() else {}
    candidate_notes = json.loads((output_dir / "candidate_notes.json").read_text(encoding="utf-8")) if (output_dir / "candidate_notes.json").exists() else {}
    filtered = json.loads((output_dir / "filtered_comment.json").read_text(encoding="utf-8")) if (output_dir / "filtered_comment.json").exists() else []
    clusters = json.loads((output_dir / "cross_note_clusters.json").read_text(encoding="utf-8")) if (output_dir / "cross_note_clusters.json").exists() else []
    privacy = json.loads((output_dir / "privacy_audit.json").read_text(encoding="utf-8")) if (output_dir / "privacy_audit.json").exists() else {}
    evaluation = json.loads((output_dir / "evaluation_report.json").read_text(encoding="utf-8")) if (output_dir / "evaluation_report.json").exists() else {}
    effective_config = json.loads((output_dir / "effective_config.json").read_text(encoding="utf-8")) if (output_dir / "effective_config.json").exists() else {}
    persona = (output_dir / "persona_report.md").read_text(encoding="utf-8") if (output_dir / "persona_report.md").exists() else ""
    reporting_cfg = cfg.get("reporting") or {}
    top_true_limit = int(reporting_cfg.get("top_true_demand_comments", 10))
    top_pain_limit = int(reporting_cfg.get("top_pain_comments", 8))
    top_complaint_limit = int(reporting_cfg.get("top_complaint_comments", 8))
    top_cluster_limit = int(reporting_cfg.get("top_clusters", 20))
    top_true = [row for row in filtered if row.get("signal_type") == "demand" and float(row.get("real_demand_score", 0)) >= 0.6][:top_true_limit]
    top_pains = [row for row in filtered if row.get("signal_type") == "pain"][:top_pain_limit]
    top_complaints = [row for row in filtered if row.get("signal_type") == "complaint"][:top_complaint_limit]
    lines = [
        "# xhs-comment-crawl report bundle",
        "",
        "## execution summary",
        f"- raw_comment_count: {signal_summary.get('raw_comment_count', 0)}",
        f"- signal_count: {signal_summary.get('signal_count', 0)}",
        f"- hit_ratio: {signal_summary.get('hit_ratio', 0)}",
        f"- true_demand_count: {signal_summary.get('true_demand_count', 0)}",
        f"- observe_pool_count: {signal_summary.get('observe_pool_count', 0)}",
        "",
        "## config summary",
        f"- threshold: {(effective_config.get('signals') or {}).get('threshold', '')}",
        f"- observe_threshold: {(effective_config.get('signals') or {}).get('observe_threshold', '')}",
        f"- clustering_enabled: {(effective_config.get('clustering') or {}).get('enabled', '')}",
        f"- privacy_enabled: {(effective_config.get('privacy') or {}).get('enabled', '')}",
        f"- max_retries_per_note: {(effective_config.get('runtime') or {}).get('max_retries_per_note', '')}",
        f"- ignored_unknown_keys: {', '.join(((effective_config.get('_meta') or {}).get('ignored_unknown_keys') or [])) or '无'}",
        "",
        "## discovery summary",
        f"- topic: {candidate_notes.get('topic', '')}",
        f"- query_type: {candidate_notes.get('query_type', '')}",
        f"- total_notes: {candidate_notes.get('total_notes', 0)}",
        f"- search_applied: {candidate_notes.get('search_applied', False)}",
        f"- search_queries: {', '.join(candidate_notes.get('search_queries', []))}",
        f"- keywords: {', '.join(candidate_notes.get('keywords', []))}",
        "",
        "## top true-demand comments",
    ]
    lines += [f"- [{row['real_demand_score']}] {row['content']} ({row.get('cluster_label') or row.get('note_title') or row.get('note_id')})" for row in top_true] or ["- 暂无"]
    lines += ["", "## top pain comments"]
    lines += [f"- [{row['real_demand_score']}] {row['content']}" for row in top_pains] or ["- 暂无"]
    lines += ["", "## top complaint comments"]
    lines += [f"- [{row['real_demand_score']}] {row['content']}" for row in top_complaints] or ["- 暂无"]
    lines += ["", f"## cross-note semantic clusters (top {top_cluster_limit})"]
    if clusters:
        for row in clusters[:top_cluster_limit]:
            lines.append(f"- [{row['signal_type']}] {row['summary']} — {row['count']} comments / {row['note_count']} notes")
    else:
        lines.append("- 【数据不足】")
    lines += ["", "## opportunity people and scene clues"]
    if persona:
        lines += [line for line in persona.splitlines()[:18] if line.strip()][:18]
    else:
        lines.append("- 【数据不足】")
    lines += ["", "## privacy and evaluation"]
    if privacy:
        lines.append(f"- privacy_passed: {privacy.get('passed')}")
        lines.append(f"- privacy_leak_count: {privacy.get('leak_count')}")
    if evaluation:
        intrinsic = evaluation.get("intrinsic", {})
        expectations = evaluation.get("expectations", {})
        lines.append(f"- noise_compression_ratio: {intrinsic.get('noise_compression_ratio')}")
        lines.append(f"- reusable_cluster_ratio: {intrinsic.get('reusable_cluster_ratio')}")
        lines.append(f"- summary_consistent: {intrinsic.get('summary_consistent')}")
        lines.append(f"- expectations_passed: {expectations.get('all_passed')}")
    lines += ["", "## user-insight standard section", "- see user_insight_report.md and final-user-insight-report.md", "", "## this week’s 3 actions"]
    insight_path = output_dir / "user_insight_report.md"
    if insight_path.exists():
        insight_text = insight_path.read_text(encoding="utf-8")
        capture = False
        action_count = 0
        for line in insight_text.splitlines():
            if line.startswith("## 九、本周可执行的 3 个动作"):
                capture = True
                continue
            if capture:
                if line.startswith("## "):
                    break
                if line.strip().startswith(("1.", "2.", "3.")):
                    lines.append(line)
                    action_count += 1
        if action_count == 0:
            lines.append("- see user_insight_report.md")
    else:
        lines.append("- 【数据不足】")
    lines += ["", "## file pointers"]
    for name in [
        "effective_config.json",
        "run_state.json",
        "candidate_notes.json",
        "candidate_notes.md",
        "raw_comments.json",
        "filtered_comment.json",
        "cross_note_clusters.json",
        "signal_summary.json",
        "evaluation_report.json",
        "privacy_audit.json",
        "true_demand_comments.csv",
        "per_note_report.md",
        "cross_notes_insights.md",
        "persona_report.md",
        "user_insight_report.md",
        "final-user-insight-report.md",
        "handoff_checklist.md",
    ]:
        path = output_dir / name
        if path.exists():
            lines.append(f"- {name}: {path}")
    bundle = output_dir / "report_bundle.md"
    bundle.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return bundle



def _discover_candidates(
    args: argparse.Namespace,
    run_dir: Path,
    cfg: dict[str, Any],
    fetch_mode: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if args.note_url:
        notes = _note_rows_from_urls(args.note_url)
        seed_keywords = [normalize_text(value) for value in (args.keywords or "").split(",") if normalize_text(value)] or ([args.topic] if args.topic else [])
        candidate = {
            "topic": args.topic,
            "query_type": "specified-note",
            "keywords": seed_keywords,
            "search_queries": seed_keywords,
            "total_notes": len(notes),
            "enriched": notes,
            "items": notes,
            "search_applied": False,
        }
        save_json(run_dir / "candidate_notes.json", candidate)
        (run_dir / "candidate_notes.md").write_text("# 指定笔记\n\n" + "\n".join(f"- {row['url']}" for row in notes), encoding="utf-8")
        return candidate, notes

    discovery_cfg = cfg.get("discovery", {})
    keyword_limit = int(discovery_cfg.get("keyword_limit", 12))
    search_limit = int(discovery_cfg.get("search_limit", keyword_limit))
    keywords = [normalize_text(value) for value in (args.keywords or "").split(",") if normalize_text(value)] or expand_keywords(args.topic, limit=keyword_limit, config=cfg)
    save_json(run_dir / "planned_keywords.json", {"topic": args.topic, "keywords": keywords})
    if fetch_mode == FETCH_MODE_MCP:
        candidate = discover_mcp(
            topic=args.topic,
            keywords=keywords,
            top=int(discovery_cfg.get("top", 12)),
            inspect_top=int(discovery_cfg.get("inspect_top", discovery_cfg.get("top", 12))),
            max_cards=int(discovery_cfg.get("max_cards", 40)),
            keyword_limit=keyword_limit,
            search_limit=search_limit,
            require_deep_discovery=bool(discovery_cfg.get("require_deep_discovery", True)),
            base_url=args.mcp_base_url,
            config=cfg,
        )
    else:
        candidate = discover_explore(
            topic=args.topic,
            keywords=keywords,
            login_mode=args.login_mode,
            cdp_url=args.cdp_url,
            top=int(discovery_cfg.get("top", 12)),
            inspect_top=int(discovery_cfg.get("inspect_top", discovery_cfg.get("top", 12))),
            scroll_rounds=int(discovery_cfg.get("scroll_rounds", 5)),
            max_cards=int(discovery_cfg.get("max_cards", 40)),
            keyword_limit=keyword_limit,
            search_limit=search_limit,
            require_deep_discovery=bool(discovery_cfg.get("require_deep_discovery", True)),
            html_file=args.html_file,
            pacing=cfg.get("crawling", {}).get("pacing"),
        )
    save_json(run_dir / "candidate_notes.json", candidate)
    (run_dir / "candidate_notes.md").write_text(render_discovery_markdown(candidate), encoding="utf-8")
    notes = candidate.get("enriched") or candidate.get("items") or []
    return candidate, notes



def _crawl_with_resume(
    args: argparse.Namespace,
    run_dir: Path,
    notes: list[dict[str, Any]],
    state: dict[str, Any],
    cfg: dict[str, Any],
    fetch_mode: str,
) -> list[dict[str, Any]]:
    crawling_cfg = cfg.get("crawling", {})
    runtime_cfg = cfg.get("runtime", {})
    pacing_cfg = crawling_cfg.get("pacing", {}) if isinstance(crawling_cfg.get("pacing", {}), dict) else {}
    privacy_cfg = cfg.get("privacy") if bool((cfg.get("privacy") or {}).get("enabled", True)) else None
    retry_failed = bool(args.retry_failed or runtime_cfg.get("retry_failed", False))
    max_attempts = 1 + int(runtime_cfg.get("max_retries_per_note", 0))
    pending = pending_notes(state, notes, retry_failed=retry_failed, max_attempts=max_attempts)
    register_notes(state, notes)

    existing_rows = _load_existing_raw_rows(run_dir) if bool(runtime_cfg.get("resume", False)) else []
    if not pending and existing_rows:
        return existing_rows

    comment_limit = int(crawling_cfg.get("comment_limit", 200))
    reply_limit = int(crawling_cfg.get("reply_limit", 10))
    scroll_speed = args.scroll_speed or crawling_cfg.get("scroll_speed", "normal")
    checkpoint_each_note = bool(crawling_cfg.get("checkpoint_each_note", True))
    fail_fast = bool(runtime_cfg.get("fail_fast", False))
    between_notes_min_ms = max(0, int(pacing_cfg.get("between_notes_min_ms", 2500) or 0))
    between_notes_max_ms = max(between_notes_min_ms, int(pacing_cfg.get("between_notes_max_ms", between_notes_min_ms) or between_notes_min_ms))

    merged_rows = list(existing_rows)
    for index, note in enumerate(pending):
        last_exception: Exception | None = None
        while int(state.get("notes", {}).get(note_key(note), {}).get("attempts", 0)) < max_attempts:
            attempt_number = int(state.get("notes", {}).get(note_key(note), {}).get("attempts", 0)) + 1
            ckpt = checkpoint_path(run_dir, note)
            try:
                mark_note_status(state, note, "running")
                save_state(run_dir / "run_state.json", state)
                if fetch_mode == FETCH_MODE_MCP:
                    rows = crawl_note_comments_via_mcp(
                        note,
                        limit=comment_limit,
                        scroll_speed=scroll_speed,
                        reply_limit=reply_limit,
                        base_url=args.mcp_base_url,
                    )
                else:
                    rows = crawl_notes_with_playwright(
                        [note],
                        limit=comment_limit,
                        scroll_rounds=int(crawling_cfg.get("scroll_rounds", 10)),
                        scroll_speed=scroll_speed,
                        reply_limit=reply_limit,
                        pacing=pacing_cfg,
                        login_mode=args.login_mode,
                        cdp_url=args.cdp_url,
                    )
                note_rows = sanitize_rows(rows, config=privacy_cfg) if privacy_cfg else rows
                if checkpoint_each_note:
                    save_json(ckpt, note_rows)
                merged_rows = _merge_rows_by_key(merged_rows, note_rows)
                mark_note_status(
                    state,
                    note,
                    "completed",
                    checkpoint=str(ckpt) if checkpoint_each_note else "",
                    comment_count=len(note_rows),
                )
                save_state(run_dir / "run_state.json", state)
                break
            except Exception as exc:
                last_exception = exc
                category = _classify_crawl_failure(exc)
                retryable = category in RETRYABLE_FAILURE_CATEGORIES and attempt_number < max_attempts
                backoff_seconds = _retry_backoff_seconds(attempt_number, category) if retryable else 0
                mark_note_status(
                    state,
                    note,
                    "failed",
                    error=str(exc),
                    category=category,
                    retryable=retryable,
                    backoff_seconds=backoff_seconds,
                )
                save_state(run_dir / "run_state.json", state)
                if retryable:
                    time.sleep(backoff_seconds)
                    continue
                if fail_fast:
                    raise
                break
        else:
            if fail_fast and last_exception is not None:
                raise last_exception
        if index < len(pending) - 1 and between_notes_max_ms > 0:
            time.sleep(random.randint(between_notes_min_ms, between_notes_max_ms) / 1000)

    if checkpoint_each_note:
        checkpoint_files = [Path(entry["checkpoint"]) for entry in state.get("notes", {}).values() if entry.get("checkpoint")]
        merged_rows = _merge_rows_by_key(existing_rows, merge_checkpoint_rows(checkpoint_files))
    _save_raw_rows(run_dir / "raw_comments.json", merged_rows, privacy_cfg=privacy_cfg)
    return merged_rows



def main() -> None:
    parser = argparse.ArgumentParser(description="Integrated Xiaohongshu mining pipeline with MCP-first routing")
    parser.add_argument("--topic", default="")
    parser.add_argument("--keywords", default="")
    parser.add_argument("--note-url", action="append", default=[])
    parser.add_argument("--comments-file", default="")
    parser.add_argument("--save-dir", default="")
    parser.add_argument("--config", default="")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--retry-failed", action="store_true")
    parser.add_argument("--labels-file", default="")
    parser.add_argument("--login-mode", choices=["auto", "cdp", "playwright-system", "playwright-bundled"], default="auto")
    parser.add_argument("--cdp-url", default="http://127.0.0.1:9222")
    parser.add_argument("--mcp-base-url", default=MCP_BASE_URL)
    parser.add_argument("--fetch-mode", choices=[FETCH_MODE_AUTO, FETCH_MODE_MCP, FETCH_MODE_PLAYWRIGHT], default=FETCH_MODE_AUTO)
    parser.add_argument("--top", type=int, default=None)
    parser.add_argument("--inspect-top", type=int, default=None)
    parser.add_argument("--keyword-limit", type=int, default=None)
    parser.add_argument("--search-limit", type=int, default=None)
    parser.add_argument("--scroll-rounds", type=int, default=None)
    parser.add_argument("--comment-limit", type=int, default=None)
    parser.add_argument("--scroll-speed", choices=["slow", "normal", "fast"], default="")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--observe-threshold", type=float, default=None)
    parser.add_argument("--enable-l2", action="store_true")
    parser.add_argument("--llm-base-url", default="")
    parser.add_argument("--llm-api-key", default="")
    parser.add_argument("--llm-model", default="")
    parser.add_argument("--html-file", default="")
    args = parser.parse_args()

    ensure_dirs()
    topic = args.topic or (Path(args.comments_file).stem if args.comments_file else "xhs-comment-crawl")
    run_dir = make_run_dir(args.save_dir, topic)

    cli_overrides: dict[str, Any] = {}
    if args.top is not None:
        cli_overrides["discovery.top"] = args.top
    if args.inspect_top is not None:
        cli_overrides["discovery.inspect_top"] = args.inspect_top
    if args.keyword_limit is not None:
        cli_overrides["discovery.keyword_limit"] = args.keyword_limit
    if args.search_limit is not None:
        cli_overrides["discovery.search_limit"] = args.search_limit
    if args.scroll_rounds is not None:
        cli_overrides["discovery.scroll_rounds"] = args.scroll_rounds
        cli_overrides["crawling.scroll_rounds"] = args.scroll_rounds
    if args.comment_limit is not None:
        cli_overrides["crawling.comment_limit"] = args.comment_limit
    if args.scroll_speed:
        cli_overrides["crawling.scroll_speed"] = args.scroll_speed
    if args.threshold is not None:
        cli_overrides["signals.threshold"] = args.threshold
    if args.observe_threshold is not None:
        cli_overrides["signals.observe_threshold"] = args.observe_threshold
    if args.enable_l2:
        cli_overrides["signals.enable_l2"] = True
    if args.resume:
        cli_overrides["runtime.resume"] = True
    if args.retry_failed:
        cli_overrides["runtime.retry_failed"] = True

    cfg = load_effective_config(user_config_path=args.config, cli_overrides=cli_overrides)
    save_effective_config(run_dir / "effective_config.json", cfg)

    mode = "raw-comments" if args.comments_file else "specified-note" if args.note_url else "topic"
    state_path = run_dir / "run_state.json"
    state = load_state(state_path, topic=topic, mode=mode, config_meta=cfg.get("_meta", {}))
    set_artifact(state, "effective_config", run_dir / "effective_config.json")
    if (cfg.get("_meta") or {}).get("ignored_unknown_keys"):
        set_metric(state, "ignored_unknown_keys", (cfg.get("_meta") or {}).get("ignored_unknown_keys"))
    save_state(state_path, state)

    try:
        if args.comments_file:
            update_stage(state, "discovery", "skipped", "raw-comments")
            source = Path(args.comments_file).expanduser().resolve()
            rows = _load_comments_file(source)
            privacy_cfg = cfg.get("privacy") if bool((cfg.get("privacy") or {}).get("enabled", True)) else None
            _save_raw_rows(run_dir / "raw_comments.json", rows, privacy_cfg=privacy_cfg)
            set_artifact(state, "raw_comments", run_dir / "raw_comments.json")
            candidate = {"topic": topic, "query_type": "offline", "total_notes": 0, "keywords": []}
            save_json(run_dir / "candidate_notes.json", candidate)
            set_artifact(state, "candidate_notes", run_dir / "candidate_notes.json")
            update_stage(state, "crawling", "completed", "raw-comments import")
        else:
            if not args.topic and not args.note_url:
                raise SystemExit("provide --topic, --note-url, or --comments-file")
            resolved_fetch_mode = _resolve_online_fetch_mode(args, cfg)
            set_metric(state, "fetch_mode", {"requested": args.fetch_mode, "resolved": resolved_fetch_mode})
            if cfg.get("runtime", {}).get("resume") and (run_dir / "candidate_notes.json").exists():
                candidate = json.loads((run_dir / "candidate_notes.json").read_text(encoding="utf-8"))
                notes = candidate.get("enriched") or candidate.get("items") or []
                set_artifact(state, "candidate_notes", run_dir / "candidate_notes.json")
                update_stage(state, "discovery", "completed", "reused candidate_notes.json")
            else:
                update_stage(state, "discovery", "running", "discovering candidate notes")
                save_state(state_path, state)
                candidate, notes = _discover_candidates(args, run_dir, cfg, resolved_fetch_mode)
                update_stage(state, "discovery", "completed", f"{len(notes)} notes")
                set_artifact(state, "candidate_notes", run_dir / "candidate_notes.json")
                if (run_dir / "candidate_notes.md").exists():
                    set_artifact(state, "candidate_notes_md", run_dir / "candidate_notes.md")
            rows = _crawl_with_resume(args, run_dir, notes, state, cfg, resolved_fetch_mode)
            update_stage(state, "crawling", "completed", f"{len(rows)} comments")
            set_artifact(state, "raw_comments", run_dir / "raw_comments.json")
        save_state(state_path, state)

        update_stage(state, "mining", "running", "signal mining")
        save_state(state_path, state)
        mining = run_mining(
            input_path=run_dir / "raw_comments.json",
            output_dir=run_dir,
            llm_base_url=args.llm_base_url,
            llm_api_key=args.llm_api_key,
            llm_model=args.llm_model,
            config=cfg,
        )
        for key, path in mining.items():
            if isinstance(path, Path):
                set_artifact(state, key, path)
        set_metric(state, "funnel", mining.get("funnel_metrics", {}))
        update_stage(state, "mining", "completed", f"{len(mining.get('rows', []))} signals")
        save_state(state_path, state)

        if bool((cfg.get("clustering") or {}).get("enabled", True)):
            update_stage(state, "clustering", "running", "semantic clustering")
            save_state(state_path, state)
            rows, clusters = cluster_signals(
                mining["rows"],
                config=cfg.get("clustering", {}),
                keywords=((cfg.get("signals") or {}).get("keywords") or {}),
            )
            write_cluster_outputs(run_dir, rows, clusters)
            render_outputs(
                rows,
                mining["raw_comment_count"],
                run_dir,
                threshold=float((cfg.get("signals") or {}).get("threshold", 0.6)),
                observe_threshold=float((cfg.get("signals") or {}).get("observe_threshold", 0.3)),
                top_clusters=clusters,
                metrics=mining.get("funnel_metrics", {}),
                reporting=cfg.get("reporting", {}),
            )
            set_artifact(state, "cross_note_clusters_json", run_dir / "cross_note_clusters.json")
            update_stage(state, "clustering", "completed", f"{len(clusters)} clusters")
        else:
            save_json(run_dir / "cross_note_clusters.json", [])
            render_outputs(
                mining["rows"],
                mining["raw_comment_count"],
                run_dir,
                threshold=float((cfg.get("signals") or {}).get("threshold", 0.6)),
                observe_threshold=float((cfg.get("signals") or {}).get("observe_threshold", 0.3)),
                top_clusters=[],
                metrics=mining.get("funnel_metrics", {}),
                reporting=cfg.get("reporting", {}),
            )
            set_artifact(state, "cross_note_clusters_json", run_dir / "cross_note_clusters.json")
            update_stage(state, "clustering", "skipped", "clustering disabled by config")
        save_state(state_path, state)

        if bool((cfg.get("privacy") or {}).get("enabled", True)):
            update_stage(state, "privacy", "running", "sanitizing artifacts")
            save_state(state_path, state)
            privacy = sanitize_artifacts(run_dir, config=cfg.get("privacy", {}))
            set_artifact(state, "privacy_audit", run_dir / "privacy_audit.json")
            set_metric(state, "privacy", privacy)
            update_stage(state, "privacy", "completed", f"passed={privacy.get('passed')}")
        else:
            update_stage(state, "privacy", "skipped", "privacy disabled by config")
        save_state(state_path, state)

        update_stage(state, "reporting", "running", "rendering reports")
        save_state(state_path, state)
        insight_outputs = generate_user_insight_bundle(run_dir, topic=topic)
        for key, value in insight_outputs.items():
            set_artifact(state, key, value)

        if bool((cfg.get("evaluation") or {}).get("enabled", True)):
            update_stage(state, "evaluation", "running", "evaluating outputs")
            save_state(state_path, state)
            evaluation = evaluate_run(run_dir, labels_file=args.labels_file, config=cfg)
            set_artifact(state, "evaluation_report_json", run_dir / "evaluation_report.json")
            if (run_dir / "evaluation_report.md").exists():
                set_artifact(state, "evaluation_report_md", run_dir / "evaluation_report.md")
            set_metric(state, "evaluation", evaluation)
            update_stage(state, "evaluation", "completed", "wrote evaluation reports")
        else:
            update_stage(state, "evaluation", "skipped", "evaluation disabled by config")

        bundle: Path | None = None
        if _reporting_output_mode(cfg) == "full":
            bundle = build_report_bundle(run_dir, cfg)
            set_artifact(state, "report_bundle", bundle)
        update_stage(state, "reporting", "completed", "report bundle ready")
        save_state(state_path, state)

        _prune_run_outputs(run_dir, cfg)

        manifest: dict[str, str] = {"run_dir": str(run_dir)}
        if _reporting_output_mode(cfg) == "lean":
            for name in sorted(LEAN_KEEP_FILES):
                path = run_dir / name
                if path.exists():
                    manifest[name.replace(".", "_").replace("-", "_")] = str(path)
        else:
            manifest.update(
                {
                    **({"report_bundle": str(bundle)} if bundle and bundle.exists() else {}),
                    **{key: str(value) for key, value in mining.items() if isinstance(value, Path) and value.exists()},
                    **{key: value for key, value in insight_outputs.items() if Path(value).exists()},
                    **({"cross_note_clusters_json": str(run_dir / "cross_note_clusters.json")} if (run_dir / "cross_note_clusters.json").exists() else {}),
                    **({"privacy_audit_json": str(run_dir / "privacy_audit.json")} if (run_dir / "privacy_audit.json").exists() else {}),
                    **({"evaluation_report_json": str(run_dir / "evaluation_report.json")} if (run_dir / "evaluation_report.json").exists() else {}),
                    **({"run_state_json": str(state_path)} if state_path.exists() else {}),
                    **({"effective_config_json": str(run_dir / "effective_config.json")} if (run_dir / "effective_config.json").exists() else {}),
                }
            )
            save_json(run_dir / "manifest.json", manifest)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    except Exception as exc:
        update_stage(state, "reporting", "failed", str(exc))
        save_state(state_path, state)
        raise


if __name__ == "__main__":
    main()
