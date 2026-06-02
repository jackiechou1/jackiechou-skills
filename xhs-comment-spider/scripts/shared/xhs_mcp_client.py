#!/usr/bin/env python3
from __future__ import annotations

from typing import Any

from scripts.shared._common import http_post_json, normalize_text, resolve_mcp_base_url


def _unwrap_success(response: dict[str, Any] | None, endpoint: str) -> Any:
    if not isinstance(response, dict):
        raise RuntimeError(f"MCP request failed: {endpoint} returned no JSON response")
    if response.get("success") is True:
        return response.get("data")
    message = normalize_text(response.get("error") or response.get("message") or response.get("code") or "unknown error")
    details = normalize_text(response.get("details") or "")
    detail_text = f" ({details})" if details else ""
    raise RuntimeError(f"MCP request failed: {endpoint}: {message}{detail_text}")


def _post(endpoint: str, payload: dict[str, Any], *, base_url: str = "", timeout: int = 60) -> Any:
    url = f"{resolve_mcp_base_url(base_url)}{endpoint}"
    response = http_post_json(url, payload, timeout=timeout, retries=2)
    return _unwrap_success(response, endpoint)


def search_feeds(
    keyword: str,
    *,
    filters: dict[str, Any] | None = None,
    base_url: str = "",
    timeout: int = 90,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"keyword": normalize_text(keyword)}
    if filters:
        payload["filters"] = filters
    data = _post("/api/v1/feeds/search", payload, base_url=base_url, timeout=timeout)
    if not isinstance(data, dict):
        raise RuntimeError("MCP search_feeds returned an unexpected payload")
    return data


def get_feed_detail(
    feed_id: str,
    xsec_token: str,
    *,
    load_all_comments: bool = False,
    comment_config: dict[str, Any] | None = None,
    base_url: str = "",
    timeout: int = 180,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "feed_id": str(feed_id),
        "xsec_token": str(xsec_token),
        "load_all_comments": bool(load_all_comments),
    }
    if comment_config:
        payload["comment_config"] = comment_config
    data = _post("/api/v1/feeds/detail", payload, base_url=base_url, timeout=timeout)
    if not isinstance(data, dict):
        raise RuntimeError("MCP get_feed_detail returned an unexpected payload")
    return data
