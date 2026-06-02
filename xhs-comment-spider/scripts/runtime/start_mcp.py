#!/usr/bin/env python3
from __future__ import annotations
import argparse
import os
import signal
import subprocess
import time
import urllib.parse

from scripts.shared._common import (
    COOKIES_PATH,
    LOG_PATH,
    MCP_BASE_URL,
    MCP_PORT,
    check_mcp_health,
    ensure_dirs,
    ensure_utf8_runtime,
    fail,
    find_binary,
    find_system_browser,
    info,
    ok,
    resolve_mcp_base_url,
    warn,
)


def _resolve_mcp_port(base_url: str = "") -> int:
    resolved = resolve_mcp_base_url(base_url)
    parsed = urllib.parse.urlparse(resolved)
    return parsed.port or MCP_PORT


def _listener_pids_for_port(port: int) -> list[int]:
    if os.name == "nt":
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            f"Get-NetTCPConnection -LocalPort {port} -State Listen -ErrorAction SilentlyContinue | "
            "Select-Object -ExpandProperty OwningProcess -Unique",
        ]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        return [int(line.strip()) for line in completed.stdout.splitlines() if line.strip().isdigit()]
    command = ["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    return [int(line.strip()) for line in completed.stdout.splitlines() if line.strip().isdigit()]


def _stop_listener_on_port(port: int, base_url: str) -> bool:
    pids = _listener_pids_for_port(port)
    if not pids:
        return not check_mcp_health(base_url)
    for pid in pids:
        info(f"stopping existing xiaohongshu-mcp listener on port {port} (pid={pid})")
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True, check=False)
        else:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
    for _ in range(10):
        time.sleep(0.5)
        if not check_mcp_health(base_url):
            return True
    return not check_mcp_health(base_url)


def start_mcp_service(base_url: str = "", raise_on_failure: bool = True, restart_if_running: bool = False) -> bool:
    ensure_utf8_runtime()
    ensure_dirs()
    resolved_base_url = resolve_mcp_base_url(base_url)
    target_port = _resolve_mcp_port(resolved_base_url)
    if check_mcp_health(resolved_base_url) and not restart_if_running:
        ok(f"xiaohongshu-mcp already running on {resolved_base_url}")
        return True
    if restart_if_running and not _stop_listener_on_port(target_port, resolved_base_url):
        fail(f"failed to stop existing xiaohongshu-mcp listener on {resolved_base_url}")
        if raise_on_failure:
            raise SystemExit(1)
        return False
    binary = find_binary("xiaohongshu-mcp")
    if not binary:
        fail("xiaohongshu-mcp binary not found. Run setup.py first.")
        if raise_on_failure:
            raise SystemExit(1)
        return False
    if not COOKIES_PATH.exists():
        warn(f"cookies file not found at {COOKIES_PATH}")
    env = os.environ.copy()
    env["COOKIES_PATH"] = str(COOKIES_PATH)
    env["XHS_MCP_PORT"] = str(target_port)
    env["XHS_MCP_BASE_URL"] = resolved_base_url
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")
    command = [str(binary), "-port", f":{target_port}", "-headless"]
    browser_path = find_system_browser()
    if browser_path:
        command.extend(["-bin", str(browser_path)])
        info(f"starting xiaohongshu-mcp with system browser: {browser_path}")
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        subprocess.Popen(command, env=env, stdout=handle, stderr=handle, start_new_session=True)
    for _ in range(8):
        time.sleep(1)
        if check_mcp_health(resolved_base_url):
            ok(f"xiaohongshu-mcp is running on {resolved_base_url}")
            return True
    fail(f"service did not become healthy on {resolved_base_url}. inspect {LOG_PATH}")
    if raise_on_failure:
        raise SystemExit(1)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Start xiaohongshu-mcp service")
    parser.add_argument("--mcp-base-url", default=MCP_BASE_URL)
    args = parser.parse_args()
    start_mcp_service(base_url=args.mcp_base_url, raise_on_failure=True)


if __name__ == "__main__":
    main()
