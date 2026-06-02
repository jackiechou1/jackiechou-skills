#!/usr/bin/env python3
from __future__ import annotations

import json
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Iterator

from scripts.shared._common import (
    COOKIES_PATH,
    DEFAULT_CDP_URL,
    EXPLORE_URL,
    PROFILE_DIR,
    SESSION_META_PATH,
    STORAGE_STATE_PATH,
    ensure_dirs,
    find_system_browser,
    info,
    is_cdp_available,
    launch_debug_browser,
    likely_logged_in_from_cookies,
    load_json,
    ok,
    save_session_meta,
    safe_import_playwright,
    state_json_valid,
    utc_now_iso,
    warn,
)

LOGIN_TEXT_TOKENS = (
    "login",
    "\u626b\u7801\u767b\u5f55",
    "\u767b\u5f55\u540e",
    "\u8bf7\u5148\u767b\u5f55",
    "\u624b\u673a\u53f7\u767b\u5f55",
    "\u91cd\u65b0\u767b\u5f55",
)
ANTI_BOT_TEXT_TOKENS = (
    "captcha",
    "verify",
    "risk",
    "\u9a8c\u8bc1\u7801",
    "\u5b89\u5168\u9a8c\u8bc1",
    "\u6ed1\u5757",
    "\u64cd\u4f5c\u592a\u9891\u7e41",
    "\u8bbf\u95ee\u8fc7\u4e8e\u9891\u7e41",
    "\u8bf7\u7a0d\u540e\u518d\u8bd5",
    "\u98ce\u63a7",
)
ANTI_BOT_URL_TOKENS = ("captcha", "verify", "risk", "safe")


def page_text_excerpt(page: Any, max_chars: int = 2000) -> str:
    try:
        body_text = page.locator("body").inner_text(timeout=2000) or ""
    except Exception:
        return ""
    return " ".join(body_text.split())[:max_chars]


def detect_page_gate(page: Any) -> str:
    url = ""
    try:
        url = str(page.url or "").lower()
    except Exception:
        url = ""
    body_text = page_text_excerpt(page).lower()
    if any(token in url for token in ANTI_BOT_URL_TOKENS) or any(token.lower() in body_text for token in ANTI_BOT_TEXT_TOKENS):
        return "anti_bot"
    if any(token.lower() in body_text for token in LOGIN_TEXT_TOKENS):
        return "login_required"
    return ""


def ensure_page_access(page: Any) -> None:
    gate = detect_page_gate(page)
    if gate == "anti_bot":
        raise RuntimeError("captcha or security verification detected on page")
    if gate == "login_required":
        raise RuntimeError("login required detected on page")


@dataclass
class BrowserSession:
    playwright: Any
    browser: Any
    context: Any
    page: Any
    mode: str
    cdp_url: str = DEFAULT_CDP_URL
    launched_process: Any | None = None
    created_pages: list[Any] = field(default_factory=list)
    external_browser: bool = False
    browser_path: str = ""

    def new_page(self, url: str | None = None):
        page = self.context.new_page()
        self.created_pages.append(page)
        if url:
            page.goto(url, wait_until="domcontentloaded")
        return page

    def ensure_url(self, url: str, wait: str = "domcontentloaded") -> None:
        if not self.page:
            self.page = self.new_page(url)
            return
        self.page.goto(url, wait_until=wait)

    def save_session(self, reason: str = "manual", login_state: str = "unknown", extra_meta: dict[str, Any] | None = None) -> dict[str, Any]:
        ensure_dirs()
        cookies = self.context.cookies()
        state = self.context.storage_state()
        STORAGE_STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        COOKIES_PATH.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), encoding="utf-8")
        meta = {
            "saved_at": utc_now_iso(),
            "reason": reason,
            "mode": self.mode,
            "cdp_url": self.cdp_url if self.mode == "cdp" else "",
            "cookie_count": len(cookies),
            "storage_state_path": str(STORAGE_STATE_PATH),
            "cookies_path": str(COOKIES_PATH),
            "session_meta_path": str(SESSION_META_PATH),
            "browser_path": self.browser_path,
            "login_state": login_state,
        }
        if extra_meta:
            meta.update(extra_meta)
        save_session_meta(meta)
        return meta

    def infer_login_state(self) -> str:
        try:
            cookies = self.context.cookies()
        except Exception:
            cookies = []
        if likely_logged_in_from_cookies(cookies):
            return "logged_in"
        gate = detect_page_gate(self.page)
        if gate == "login_required":
            return "login_required"
        if gate == "anti_bot":
            return "anti_bot"
        if state_json_valid():
            return "likely_logged_in"
        return "unknown"

    def close(self) -> None:
        for page in list(self.created_pages):
            try:
                if not page.is_closed():
                    page.close()
            except Exception:
                pass
        if self.mode != "cdp":
            try:
                self.context.close()
            except Exception:
                pass
            try:
                self.browser.close()
            except Exception:
                pass
        try:
            self.playwright.stop()
        except Exception:
            pass


def require_playwright() -> None:
    if not safe_import_playwright():
        raise RuntimeError("playwright python package is not installed. run scripts/setup.py first.")


@contextmanager
def open_browser_session(
    mode: str = "auto",
    cdp_url: str = DEFAULT_CDP_URL,
    start_url: str | None = EXPLORE_URL,
    headless: bool = False,
    allow_launch_browser: bool = True,
) -> Iterator[BrowserSession]:
    require_playwright()
    from playwright.sync_api import sync_playwright

    ensure_dirs()
    chosen = mode
    launched_process = None
    browser_path = ""

    playwright = sync_playwright().start()
    browser = None
    context = None
    page = None
    external_browser = False

    try:
        if mode == "auto":
            browser_file = find_system_browser()
            has_system_browser = browser_file is not None
            cdp_ready = is_cdp_available(cdp_url)
            if cdp_ready:
                chosen = "cdp"
            elif state_json_valid():
                chosen = "playwright-system" if has_system_browser else "playwright-bundled"
            elif allow_launch_browser and has_system_browser:
                chosen = "cdp"
            else:
                chosen = "playwright-system" if has_system_browser else "playwright-bundled"

        if chosen == "cdp":
            if not is_cdp_available(cdp_url):
                if not allow_launch_browser:
                    raise RuntimeError("cdp endpoint unavailable and auto browser start is disabled")
                browser_file = find_system_browser()
                if browser_file is None:
                    raise RuntimeError("cdp mode requires a system Chrome/Edge/Chromium browser")
                info(f"starting debug browser: {browser_file}")
                launched_process = launch_debug_browser(cdp_url=cdp_url, browser_path=browser_file)
                browser_path = str(browser_file)
            else:
                browser_file = find_system_browser()
                browser_path = str(browser_file) if browser_file else ""
            browser = playwright.chromium.connect_over_cdp(cdp_url)
            if not browser.contexts:
                raise RuntimeError("cdp browser has no default context; close other automation tools and retry")
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else context.new_page()
            external_browser = True
        elif chosen == "playwright-system":
            browser_file = find_system_browser()
            if browser_file is None:
                raise RuntimeError("playwright-system mode requires a system Chrome/Edge/Chromium browser")
            browser_path = str(browser_file)
            browser = playwright.chromium.launch(executable_path=browser_path, headless=headless)
            storage_state = str(STORAGE_STATE_PATH) if STORAGE_STATE_PATH.exists() else None
            context = browser.new_context(storage_state=storage_state)
            page = context.new_page()
        elif chosen == "playwright-bundled":
            browser = playwright.chromium.launch(headless=headless)
            storage_state = str(STORAGE_STATE_PATH) if STORAGE_STATE_PATH.exists() else None
            context = browser.new_context(storage_state=storage_state)
            page = context.new_page()
        else:
            raise RuntimeError(f"unsupported browser session mode: {mode}")

        if start_url:
            try:
                page.goto(start_url, wait_until="domcontentloaded")
            except Exception:
                warn(f"failed to open initial page: {start_url}")

        session = BrowserSession(
            playwright=playwright,
            browser=browser,
            context=context,
            page=page,
            mode=chosen,
            cdp_url=cdp_url,
            launched_process=launched_process,
            external_browser=external_browser,
            browser_path=browser_path,
        )
        yield session
    finally:
        try:
            if page and context:
                login_state = "unknown"
                try:
                    login_state = BrowserSession(playwright, browser, context, page, chosen, cdp_url).infer_login_state()
                except Exception:
                    login_state = "unknown"
                if login_state in {"logged_in", "likely_logged_in"} or load_json(STORAGE_STATE_PATH, default={}):
                    try:
                        cookies = context.cookies()
                        state = context.storage_state()
                        STORAGE_STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
                        COOKIES_PATH.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), encoding="utf-8")
                        save_session_meta(
                            {
                                "saved_at": utc_now_iso(),
                                "reason": "browser_session_exit",
                                "mode": chosen,
                                "cdp_url": cdp_url if chosen == "cdp" else "",
                                "cookie_count": len(cookies),
                                "login_state": login_state,
                                "browser_path": browser_path,
                            }
                        )
                    except Exception:
                        pass
        finally:
            try:
                # Don't close the user's debug browser in CDP mode.
                if chosen != "cdp":
                    if context:
                        context.close()
                    if browser:
                        browser.close()
            finally:
                try:
                    playwright.stop()
                except Exception:
                    pass


def wait_for_login(session: BrowserSession, timeout_seconds: int = 300, poll_seconds: int = 3) -> dict[str, Any]:
    deadline = time.time() + timeout_seconds
    last_state = "unknown"
    while time.time() < deadline:
        state = session.infer_login_state()
        last_state = state
        if state in {"logged_in", "likely_logged_in"}:
            meta = session.save_session(reason="qr_login", login_state=state)
            ok("session state saved")
            return meta
        time.sleep(poll_seconds)
    raise RuntimeError(f"login timed out after {timeout_seconds}s; last_state={last_state}")
