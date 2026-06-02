#!/usr/bin/env python3
"""
fetch_article.py -- Web article fetcher for speaking practice.

Fetches article text from TED transcripts, FT, Economist, or generic URLs.
Falls back gracefully if content is paywalled or unavailable.

Usage:
    python fetch_article.py --url "https://..." --output output.md
    python fetch_article.py --url "https://ted.com/talks/.../transcript" --output ted_talk.md

Requires:
    pip install requests beautifulsoup4 lxml
"""

import argparse
import re
import sys
import time
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: Install dependencies:  pip install requests beautifulsoup4 lxml", file=sys.stderr)
    sys.exit(1)


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
}

TIMEOUT = 15


# ---------------------------------------------------------------------------
# Source-specific extractors
# ---------------------------------------------------------------------------

def fetch_ted(url: str) -> dict:
    """Fetch TED talk transcript."""
    if "/transcript" not in url:
        url = url.rstrip("/") + "/transcript"
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    # Title
    title_el = soup.find("h1") or soup.find("title")
    title = title_el.get_text(strip=True) if title_el else "TED Talk"
    title = re.sub(r"\s*\|.*$", "", title)

    # Transcript paragraphs
    transcript_divs = soup.select("div[class*='transcript'] p, div[class*='talk-transcript'] p")
    if not transcript_divs:
        # Fallback: look for data in script tags or main content
        transcript_divs = soup.select("article p, main p, .content p")

    paragraphs = []
    for p in transcript_divs:
        text = p.get_text(strip=True)
        if text and len(text) > 20:
            paragraphs.append(text)

    if not paragraphs:
        raise ValueError("Could not extract transcript from TED page.")

    return {
        "title": title,
        "source": "TED Talk",
        "url": url,
        "paragraphs": paragraphs,
    }


def fetch_ft(url: str) -> dict:
    """Fetch Financial Times article (free articles only)."""
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    if resp.status_code == 403 or "barrier" in resp.text.lower()[:2000]:
        raise PermissionError("FT article is behind a paywall.")
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    title_el = soup.find("h1")
    title = title_el.get_text(strip=True) if title_el else "FT Article"

    body = soup.select("article p, .article-body p, .body-content p")
    paragraphs = [p.get_text(strip=True) for p in body if len(p.get_text(strip=True)) > 30]

    if not paragraphs:
        raise ValueError("Could not extract article body from FT page.")

    return {
        "title": title,
        "source": "Financial Times",
        "url": url,
        "paragraphs": paragraphs,
    }


def fetch_economist(url: str) -> dict:
    """Fetch Economist article (free articles only)."""
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    if resp.status_code == 403 or "subscribe" in resp.text.lower()[:3000]:
        raise PermissionError("Economist article is behind a paywall.")
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    title_el = soup.find("h1") or soup.find("title")
    title = title_el.get_text(strip=True) if title_el else "Economist Article"
    title = re.sub(r"\s*\|.*$", "", title)

    body = soup.select("article p, .article-body p, .ds-layout-grid p")
    paragraphs = [p.get_text(strip=True) for p in body if len(p.get_text(strip=True)) > 30]

    if not paragraphs:
        raise ValueError("Could not extract article body from Economist page.")

    return {
        "title": title,
        "source": "The Economist",
        "url": url,
        "paragraphs": paragraphs,
    }


def fetch_generic(url: str) -> dict:
    """Generic article fetcher for any URL."""
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    # Remove scripts, styles, nav
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()

    title_el = soup.find("h1") or soup.find("title")
    title = title_el.get_text(strip=True) if title_el else "Article"

    # Try article tag first, then main, then body
    container = soup.find("article") or soup.find("main") or soup.find("body")
    paragraphs = []
    if container:
        for p in container.find_all("p"):
            text = p.get_text(strip=True)
            if len(text) > 40:
                paragraphs.append(text)

    if not paragraphs:
        raise ValueError("Could not extract meaningful content from the URL.")

    return {
        "title": title,
        "source": "Web Article",
        "url": url,
        "paragraphs": paragraphs,
    }


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def detect_source(url: str) -> str:
    """Detect source type from URL."""
    url_lower = url.lower()
    if "ted.com" in url_lower:
        return "ted"
    elif "ft.com" in url_lower:
        return "ft"
    elif "economist.com" in url_lower:
        return "economist"
    else:
        return "generic"


def fetch_article(url: str, source: str = None) -> dict:
    """Main entry point: fetch article from URL."""
    if source is None:
        source = detect_source(url)

    fetchers = {
        "ted": fetch_ted,
        "ft": fetch_ft,
        "economist": fetch_economist,
        "generic": fetch_generic,
    }

    fetcher = fetchers.get(source, fetch_generic)

    try:
        result = fetcher(url)
        result["crawl_status"] = "success"
        return result
    except PermissionError as e:
        return {"crawl_status": "paywall", "error": str(e), "url": url, "source": source}
    except Exception as e:
        return {"crawl_status": "failed", "error": str(e), "url": url, "source": source}


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def save_as_markdown(data: dict, output_path: Path) -> None:
    """Save fetched article as a raw Markdown file for further processing."""
    lines = []
    lines.append(f"# {data['title']}")
    lines.append("")
    lines.append(f"**Source**: {data.get('source', 'Unknown')}")
    lines.append(f"**URL**: {data.get('url', 'N/A')}")
    lines.append(f"**Crawl status**: {data.get('crawl_status', 'unknown')}")
    lines.append("")
    lines.append("---")
    lines.append("")

    for i, para in enumerate(data.get("paragraphs", []), 1):
        lines.append(para)
        lines.append("")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved: {output_path} ({len(data.get('paragraphs', []))} paragraphs)")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Fetch article for speaking practice.")
    parser.add_argument("--url", required=True, help="Article URL to fetch.")
    parser.add_argument("--source", choices=["ted", "ft", "economist", "generic"],
                        default=None, help="Force source type (auto-detected if omitted).")
    parser.add_argument("--output", default="fetched_article.md",
                        help="Output Markdown file path.")
    args = parser.parse_args()

    print(f"Fetching: {args.url}")
    print(f"Source:   {args.source or '(auto-detect)'}")
    print()

    data = fetch_article(args.url, args.source)

    if data["crawl_status"] == "success":
        save_as_markdown(data, Path(args.output))
    elif data["crawl_status"] == "paywall":
        print(f"PAYWALL: {data['error']}", file=sys.stderr)
        print("Falling back to style-mimicking generation is recommended.", file=sys.stderr)
        sys.exit(2)
    else:
        print(f"FAILED: {data['error']}", file=sys.stderr)
        print("Falling back to style-mimicking generation is recommended.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
