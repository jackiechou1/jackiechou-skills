#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

SKILL_NAME = "xhs-comment-crawl"
EXPLORE_URL = "https://www.xiaohongshu.com/explore"
DEFAULT_CDP_URL = os.environ.get("XHS_CDP_URL", "http://127.0.0.1:9222")

APP_DIR = Path.home() / ".local" / "share" / SKILL_NAME
BIN_DIR = APP_DIR / "bin"
STATE_DIR = APP_DIR / "state"
RUN_DIR = APP_DIR / "run"
PROFILE_DIR = APP_DIR / "chrome-profile"
OUTPUT_ROOT = APP_DIR / "runs"

STORAGE_STATE_PATH = STATE_DIR / "xhs_storage_state.json"
COOKIES_PATH = STATE_DIR / "cookies.json"
SESSION_META_PATH = STATE_DIR / "session_meta.json"
LOG_PATH = RUN_DIR / "mcp-server.log"

MCP_PORT = int(os.environ.get("XHS_MCP_PORT", "18060"))
MCP_BASE_URL = os.environ.get("XHS_MCP_BASE_URL", f"http://127.0.0.1:{MCP_PORT}").rstrip("/")
MCP_REPO = os.environ.get("XHS_MCP_REPO", "xpzouying/xiaohongshu-mcp")

SEARCH_DIRS = [
    os.environ.get("CLAUDE_PLUGIN_ROOT", ""),
    os.environ.get("OPENCLAW_SKILL_ROOT", ""),
    os.environ.get("GEMINI_EXTENSION_DIR", ""),
    os.path.expanduser("~/.claude/skills/xhs-comment-crawl"),
    os.path.expanduser("~/.agents/skills/xhs-comment-crawl"),
    os.path.expanduser("~/.codex/skills/xhs-comment-crawl"),
    os.path.expanduser("~/.gemini/extensions/xhs-comment-crawl"),
]


def ensure_utf8_runtime() -> None:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("PYTHONUTF8", "1")
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


ensure_utf8_runtime()


def ensure_dirs() -> None:
    for path in (APP_DIR, BIN_DIR, STATE_DIR, RUN_DIR, PROFILE_DIR, OUTPUT_ROOT):
        path.mkdir(parents=True, exist_ok=True)


def find_skill_root() -> Path:
    current = Path(__file__).resolve().parent.parent.parent
    if (current / "SKILL.md").exists():
        return current
    for raw in SEARCH_DIRS:
        if raw and (Path(raw) / "scripts" / "run_pipeline.py").exists():
            return Path(raw)
    return current


def detect_platform() -> tuple[str, str]:
    system = platform.system().lower()
    machine = platform.machine().lower()
    arch_map = {
        "arm64": "arm64",
        "aarch64": "arm64",
        "x86_64": "amd64",
        "amd64": "amd64",
    }
    arch = arch_map.get(machine)
    if arch is None:
        raise RuntimeError(f"unsupported architecture: {machine}")
    return system, arch


def get_binary_name(prefix: str) -> str:
    system, arch = detect_platform()
    suffix = ".exe" if system == "windows" else ""
    return f"{prefix}-{system}-{arch}{suffix}"


def find_binary(prefix: str) -> Path | None:
    path = BIN_DIR / get_binary_name(prefix)
    return path if path.exists() else None


def normalize_text(text: Any) -> str:
    return " ".join(str(text or "").split()).strip()


CHINESE_NUMBER_RE = re.compile(r"(-?\d+(?:\.\d+)?)\s*([万亿]?)")


def as_int(value: Any) -> int:
    if value is None:
        return 0
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip().lower().replace(",", "")
    if not text:
        return 0
    try:
        if text.endswith("万"):
            return int(float(text[:-1]) * 10000)
        if text.endswith("亿"):
            return int(float(text[:-1]) * 100000000)
        return int(float(text))
    except Exception:
        match = CHINESE_NUMBER_RE.search(text)
        if not match:
            return 0
        number, unit = match.groups()
        factor = 10000 if unit == "万" else 100000000 if unit == "亿" else 1
        return int(float(number) * factor)


def info(msg: str) -> None:
    print(f"[info] {msg}")


def ok(msg: str) -> None:
    print(f"[ok] {msg}")


def warn(msg: str) -> None:
    print(f"[warn] {msg}")


def fail(msg: str) -> None:
    print(f"[error] {msg}", file=sys.stderr)


def safe_import_playwright() -> bool:
    try:
        import playwright  # noqa: F401
        return True
    except Exception:
        return False


def http_get_json(url: str, timeout: int = 5) -> dict[str, Any] | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{SKILL_NAME}/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def http_post_json(
    url: str,
    payload: dict[str, Any],
    timeout: int = 20,
    retries: int = 2,
) -> dict[str, Any] | None:
    data = json.dumps(payload).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": f"{SKILL_NAME}/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            if attempt == retries - 1:
                fail(f"POST {url} failed: {exc}")
            else:
                time.sleep(2 ** attempt)
    return None


def resolve_mcp_base_url(base_url: str = "") -> str:
    return (base_url or MCP_BASE_URL).rstrip("/")


def check_mcp_health(base_url: str = "") -> bool:
    data = http_get_json(f"{resolve_mcp_base_url(base_url)}/health", timeout=2)
    return isinstance(data, dict) and data.get("success") is True


def check_mcp_login(base_url: str = "") -> bool:
    data = http_get_json(f"{resolve_mcp_base_url(base_url)}/api/v1/login/status", timeout=30)
    return isinstance(data, dict) and data.get("data", {}).get("is_logged_in") is True


def save_json(path: Path | str, data: Any) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_json(path: Path | str, default: Any = None) -> Any:
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def slugify(text: str) -> str:
    value = re.sub(r"\s+", "-", text.strip().lower())
    value = re.sub(r"[^\w\-\u4e00-\u9fff]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "xhs-run"


def sha8(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]


def similarity(a: str, b: str) -> float:
    from difflib import SequenceMatcher

    return SequenceMatcher(None, a, b).ratio()


def extract_feed_id(url: str) -> str:
    match = re.search(r"/explore/([^/?#]+)", url)
    return match.group(1) if match else ""


def extract_xsec_token(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    params = urllib.parse.parse_qs(parsed.query)
    values = params.get("xsec_token") or params.get("xsecToken") or []
    return values[0] if values else ""


def storage_state_cookie_count(path: Path = STORAGE_STATE_PATH) -> int:
    data = load_json(path, default={}) or {}
    cookies = data.get("cookies") if isinstance(data, dict) else []
    return len(cookies) if isinstance(cookies, list) else 0


def session_cookie_count() -> int:
    if STORAGE_STATE_PATH.exists():
        return storage_state_cookie_count(STORAGE_STATE_PATH)
    if COOKIES_PATH.exists():
        data = load_json(COOKIES_PATH, default=[]) or []
        if isinstance(data, list):
            return len(data)
        if isinstance(data, dict) and isinstance(data.get("cookies"), list):
            return len(data["cookies"])
    return 0


def save_session_meta(meta: dict[str, Any]) -> Path:
    meta = dict(meta)
    meta.setdefault("saved_at", int(time.time()))
    return save_json(SESSION_META_PATH, meta)


def load_session_meta() -> dict[str, Any]:
    data = load_json(SESSION_META_PATH, default={})
    return data if isinstance(data, dict) else {}


def session_files_exist() -> bool:
    return STORAGE_STATE_PATH.exists() or COOKIES_PATH.exists()


def likely_logged_in_from_cookies(cookies: list[dict[str, Any]] | None) -> bool:
    if not cookies:
        return False
    names = {str(c.get("name", "")).lower() for c in cookies if isinstance(c, dict)}
    if len(names) >= 6:
        return True
    return any(token in name for name in names for token in ("session", "web_session", "webid", "a1", "gid"))


def state_json_valid() -> bool:
    data = load_json(STORAGE_STATE_PATH, default={})
    if not isinstance(data, dict):
        return False
    cookies = data.get("cookies")
    return isinstance(cookies, list) and likely_logged_in_from_cookies(cookies)


def cookies_json_valid() -> bool:
    data = load_json(COOKIES_PATH, default=[])
    if isinstance(data, list):
        return likely_logged_in_from_cookies(data)
    if isinstance(data, dict) and isinstance(data.get("cookies"), list):
        return likely_logged_in_from_cookies(data.get("cookies"))
    return False


def is_cdp_available(cdp_url: str = DEFAULT_CDP_URL, timeout: float = 1.0) -> bool:
    parsed = urllib.parse.urlparse(cdp_url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or 9222
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def wait_for_cdp(cdp_url: str = DEFAULT_CDP_URL, timeout: float = 15.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if is_cdp_available(cdp_url, timeout=1.0):
            return True
        time.sleep(0.5)
    return False


def _browser_candidates() -> list[str]:
    system = platform.system().lower()
    home = str(Path.home())
    if system == "darwin":
        return [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    if system == "windows":
        local = os.environ.get("LOCALAPPDATA", fr"{home}\\AppData\\Local")
        program_files = os.environ.get("PROGRAMFILES", r"C:\\Program Files")
        program_files_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\\Program Files (x86)")
        return [
            fr"{local}\\Google\\Chrome\\Application\\chrome.exe",
            fr"{local}\\Microsoft\\Edge\\Application\\msedge.exe",
            fr"{program_files}\\Google\\Chrome\\Application\\chrome.exe",
            fr"{program_files}\\Microsoft\\Edge\\Application\\msedge.exe",
            fr"{program_files_x86}\\Google\\Chrome\\Application\\chrome.exe",
            fr"{program_files_x86}\\Microsoft\\Edge\\Application\\msedge.exe",
        ]
    return [
        shutil.which("google-chrome") or "",
        shutil.which("google-chrome-stable") or "",
        shutil.which("chromium-browser") or "",
        shutil.which("chromium") or "",
        shutil.which("microsoft-edge") or "",
        shutil.which("microsoft-edge-stable") or "",
    ]


def find_system_browser() -> Path | None:
    seen: set[str] = set()
    for candidate in _browser_candidates():
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        path = Path(candidate)
        if path.exists() and path.is_file():
            return path
    return None


def playwright_browser_cache_exists() -> bool:
    cache_root = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if cache_root:
        root = Path(cache_root).expanduser()
        if root.exists() and any(p.is_dir() for p in root.iterdir()):
            return True
    home = Path.home()
    candidates = [
        home / ".cache" / "ms-playwright",
        home / "Library" / "Caches" / "ms-playwright",
        Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" if os.environ.get("LOCALAPPDATA") else None,
    ]
    for path in candidates:
        if path and path.exists() and any(p.is_dir() for p in path.iterdir()):
            return True
    return False


def launch_debug_browser(
    cdp_url: str = DEFAULT_CDP_URL,
    start_url: str = EXPLORE_URL,
    browser_path: Path | None = None,
    extra_args: list[str] | None = None,
) -> subprocess.Popen[str]:
    ensure_dirs()
    browser = browser_path or find_system_browser()
    if browser is None:
        raise RuntimeError("no system browser found for cdp login")
    parsed = urllib.parse.urlparse(cdp_url)
    port = parsed.port or 9222
    args = [
        str(browser),
        f"--remote-debugging-port={port}",
        f"--user-data-dir={PROFILE_DIR}",
        "--new-window",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-popup-blocking",
        start_url,
    ]
    if extra_args:
        args[1:1] = extra_args
    creationflags = 0
    if platform.system().lower() == "windows":
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP  # type: ignore[attr-defined]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=creationflags)
    if not wait_for_cdp(cdp_url, timeout=20):
        raise RuntimeError(f"cdp endpoint did not become available: {cdp_url}")
    return proc


def utc_now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
