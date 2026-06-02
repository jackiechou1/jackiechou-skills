#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.shared._common import (
    COOKIES_PATH,
    DEFAULT_CDP_URL,
    EXPLORE_URL,
    SESSION_META_PATH,
    STORAGE_STATE_PATH,
    check_mcp_login,
    cookies_json_valid,
    ensure_dirs,
    fail,
    info,
    load_json,
    ok,
    save_json,
)
from scripts.browser.browser_session import open_browser_session, wait_for_login


def cookies_to_storage_state(cookies_path: Path = COOKIES_PATH, state_path: Path = STORAGE_STATE_PATH) -> bool:
    if not cookies_path.exists():
        return False
    try:
        data: Any = json.loads(cookies_path.read_text(encoding="utf-8"))
    except Exception:
        return False
    cookies: list[dict[str, Any]] = []
    if isinstance(data, list):
        cookies = [x for x in data if isinstance(x, dict)]
    elif isinstance(data, dict):
        if isinstance(data.get("cookies"), list):
            cookies = [x for x in data["cookies"] if isinstance(x, dict)]
        elif isinstance(data.get("data"), list):
            cookies = [x for x in data["data"] if isinstance(x, dict)]
    if not cookies:
        return False
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps({"cookies": cookies, "origins": []}, ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def import_session_files(cookies_file: str = "", storage_state_file: str = "") -> dict[str, Any]:
    ensure_dirs()
    imported: dict[str, Any] = {"cookies_imported": False, "storage_state_imported": False}
    if storage_state_file:
        src = Path(storage_state_file).expanduser().resolve()
        data = load_json(src, default={})
        if not isinstance(data, dict):
            raise RuntimeError("storage state file must be a JSON object")
        save_json(STORAGE_STATE_PATH, data)
        imported["storage_state_imported"] = True
    if cookies_file:
        src = Path(cookies_file).expanduser().resolve()
        data = load_json(src, default=[])
        if not isinstance(data, (list, dict)):
            raise RuntimeError("cookies file must be a JSON list or object")
        save_json(COOKIES_PATH, data)
        imported["cookies_imported"] = True
        if not imported["storage_state_imported"]:
            imported["storage_state_imported"] = cookies_to_storage_state(COOKIES_PATH, STORAGE_STATE_PATH)
    meta = {
        "saved_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
        "reason": "import",
        **imported,
        "cookie_count": len(load_json(COOKIES_PATH, default=[])) if COOKIES_PATH.exists() else 0,
    }
    save_json(SESSION_META_PATH, meta)
    return meta


def run_browser_login(mode: str, cdp_url: str, timeout_seconds: int) -> dict[str, Any]:
    with open_browser_session(mode=mode, cdp_url=cdp_url, start_url=EXPLORE_URL) as session:
        info("browser ready; scan the QR code if Xiaohongshu asks for login")
        meta = wait_for_login(session, timeout_seconds=timeout_seconds)
        return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="Persist Xiaohongshu login state for xhs-comment-crawl")
    parser.add_argument(
        "--mode",
        choices=["auto", "cdp", "playwright-system", "playwright-bundled", "import"],
        default="auto",
    )
    parser.add_argument("--cdp-url", default=DEFAULT_CDP_URL)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--cookies-file", default="")
    parser.add_argument("--storage-state-file", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        if args.mode == "import":
            if not (args.cookies_file or args.storage_state_file):
                raise RuntimeError("import mode requires --cookies-file and/or --storage-state-file")
            result = import_session_files(cookies_file=args.cookies_file, storage_state_file=args.storage_state_file)
        else:
            result = run_browser_login(mode=args.mode, cdp_url=args.cdp_url, timeout_seconds=args.timeout)
    except Exception as exc:
        fail(str(exc))
        raise SystemExit(1)

    if cookies_json_valid():
        ok("local session files look usable")
    if check_mcp_login():
        info("xiaohongshu-mcp also reports logged in")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"saved storage_state={STORAGE_STATE_PATH}")
        print(f"saved cookies={COOKIES_PATH}")
        print(f"saved session_meta={SESSION_META_PATH}")


if __name__ == "__main__":
    main()
