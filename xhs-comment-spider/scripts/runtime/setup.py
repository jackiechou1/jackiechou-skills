#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from scripts.shared._common import ensure_dirs, find_skill_root, find_system_browser, info, ok, playwright_browser_cache_exists, safe_import_playwright, warn


def ensure_python_deps() -> dict[str, bool]:
    requirements = find_skill_root() / "requirements.txt"
    result = {"playwright_python_ready": False}
    if safe_import_playwright():
        result["playwright_python_ready"] = True
        ok("Playwright Python package already installed")
        return result
    info("Installing Python dependencies")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(requirements)])
    result["playwright_python_ready"] = safe_import_playwright()
    return result


def ensure_playwright_browser(download: bool = False) -> dict[str, bool | str]:
    result: dict[str, bool | str] = {
        "bundled_browser_available": playwright_browser_cache_exists(),
        "system_browser_found": str(find_system_browser() or ""),
        "download_attempted": False,
    }
    if result["bundled_browser_available"]:
        ok("Playwright browser cache already present")
        return result
    if result["system_browser_found"]:
        info(f"Using system browser: {result['system_browser_found']}")
        return result
    if not download:
        warn("No system browser found and browser download was skipped")
        return result
    info("Attempting to install Playwright Chromium browser")
    result["download_attempted"] = True
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    result["bundled_browser_available"] = playwright_browser_cache_exists()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Install local runtime for xhs-comment-crawl")
    parser.add_argument("--only-python", action="store_true")
    parser.add_argument("--download-browser", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    ensure_dirs()
    result: dict[str, object] = {}
    result.update(ensure_python_deps())
    if not args.only_python:
        result.update(ensure_playwright_browser(download=args.download_browser))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    ok("Setup complete")


if __name__ == "__main__":
    main()
