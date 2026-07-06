"""Fetch a careers page as HTML.

Featured engine is **Firecrawl** (handles JS-heavy pages, anti-bot, and returns
clean content) when ``FIRECRAWL_API_KEY`` is set. Without a key it falls back to
a plain HTTP fetch — so the app runs at $0, and the whole test suite runs
offline from a saved sample.
"""

from __future__ import annotations

from pathlib import Path

from . import config


def fetch(url: str, prefer_firecrawl: bool = True) -> tuple[str, str]:
    """Return (html, engine) where engine is 'firecrawl' or 'basic'."""
    if prefer_firecrawl and config.FIRECRAWL_API_KEY:
        html = _firecrawl(url)
        if html:
            return html, "firecrawl"
    return _basic(url), "basic"


def _firecrawl(url: str) -> str:
    try:
        from firecrawl import FirecrawlApp
    except ImportError:
        return ""
    try:
        app = FirecrawlApp(api_key=config.FIRECRAWL_API_KEY)
        doc = app.scrape_url(url, params={"formats": ["html"]})
        # SDK returns a dict-like; be tolerant of shape changes.
        if isinstance(doc, dict):
            return doc.get("html") or doc.get("data", {}).get("html", "") or ""
        return getattr(doc, "html", "") or ""
    except Exception:  # noqa: BLE001 — fall back to the basic fetcher
        return ""


def _basic(url: str) -> str:
    import httpx

    r = httpx.get(
        url,
        headers={"User-Agent": config.USER_AGENT},
        follow_redirects=True,
        timeout=30,
    )
    r.raise_for_status()
    return r.text


def fetch_from_file(path: str | Path) -> str:
    """Load saved HTML — used by tests and the bundled offline demo."""
    return Path(path).read_text(encoding="utf-8")
