#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from scripts.shared._common import (
    COOKIES_PATH,
    DEFAULT_CDP_URL,
    MCP_BASE_URL,
    SESSION_META_PATH,
    STORAGE_STATE_PATH,
    check_mcp_health,
    check_mcp_login,
    cookies_json_valid,
    ensure_dirs,
    find_binary,
    find_system_browser,
    is_cdp_available,
    load_session_meta,
    playwright_browser_cache_exists,
    safe_import_playwright,
    session_cookie_count,
    state_json_valid,
)


def collect_status(cdp_url: str = DEFAULT_CDP_URL, mcp_base_url: str = MCP_BASE_URL) -> dict:
    ensure_dirs()
    playwright_installed = safe_import_playwright()
    system_browser = find_system_browser()
    cdp_available = is_cdp_available(cdp_url) if playwright_installed else False
    state_valid = state_json_valid()
    cookies_valid = cookies_json_valid()
    session_meta = load_session_meta()

    mcp_binary_installed = find_binary("xiaohongshu-mcp") is not None
    login_binary_installed = find_binary("xiaohongshu-login") is not None
    mcp_running = check_mcp_health(mcp_base_url)
    xhs_logged_in_mcp = check_mcp_login(mcp_base_url) if mcp_running else False

    login_route_available = playwright_installed and bool(cdp_available or system_browser or playwright_browser_cache_exists())
    browser_discovery_route_available = login_route_available and (state_valid or cookies_valid or cdp_available)
    playwright_comment_crawl_route_available = browser_discovery_route_available
    mcp_discovery_route_available = mcp_running and xhs_logged_in_mcp
    mcp_comment_crawl_route_available = mcp_running and xhs_logged_in_mcp
    raw_comments_route_available = True

    blockers = []
    next_actions = []
    if not mcp_comment_crawl_route_available and not playwright_comment_crawl_route_available:
        if not mcp_running:
            blockers.append("mcp_service_unavailable")
            next_actions.append(f"start xiaohongshu-mcp and verify {mcp_base_url}/health")
        elif not xhs_logged_in_mcp:
            blockers.append("mcp_login_required")
            next_actions.append(f"complete login in xiaohongshu-mcp and verify {mcp_base_url}/api/v1/login/status")
        if not playwright_comment_crawl_route_available:
            blockers.append("playwright_login_required")
            next_actions.append(f"complete browser login or attach to CDP endpoint {cdp_url}")

    suggested_route = "raw-comments"
    if mcp_comment_crawl_route_available:
        suggested_route = "mcp-http"
    elif playwright_comment_crawl_route_available:
        suggested_route = "playwright"

    return {
        "playwright_installed": playwright_installed,
        "playwright_bundled_browser_available": playwright_browser_cache_exists(),
        "system_browser_found": str(system_browser) if system_browser else "",
        "cdp_endpoint_available": cdp_available,
        "cdp_url": cdp_url,
        "state_json_exists": STORAGE_STATE_PATH.exists(),
        "state_json_valid": state_valid,
        "cookies_json_exists": COOKIES_PATH.exists(),
        "cookies_json_valid": cookies_valid,
        "session_meta_exists": SESSION_META_PATH.exists(),
        "session_meta": session_meta,
        "state_cookie_count": session_cookie_count(),
        "login_route_available": login_route_available,
        "browser_discovery_route_available": browser_discovery_route_available,
        "playwright_comment_crawl_route_available": playwright_comment_crawl_route_available,
        "mcp_base_url": mcp_base_url,
        "mcp_discovery_route_available": mcp_discovery_route_available,
        "mcp_comment_crawl_route_available": mcp_comment_crawl_route_available,
        "raw_comments_route_available": raw_comments_route_available,
        "mcp_binary_installed": mcp_binary_installed,
        "login_binary_installed": login_binary_installed,
        "mcp_running": mcp_running,
        "xhs_logged_in_mcp": xhs_logged_in_mcp,
        "suggested_route": suggested_route,
        "blockers": blockers,
        "next_actions": next_actions,
        "all_ready": mcp_comment_crawl_route_available or playwright_comment_crawl_route_available,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Check readiness for xhs-comment-crawl")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--cdp-url", default=DEFAULT_CDP_URL)
    parser.add_argument("--mcp-base-url", default=MCP_BASE_URL)
    args = parser.parse_args()
    status = collect_status(cdp_url=args.cdp_url, mcp_base_url=args.mcp_base_url)
    if args.json:
        print(json.dumps(status, ensure_ascii=False, indent=2))
    else:
        for key, value in status.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
