"""Fetch a careers page as HTML — 100% free, no API key, no credits.

Two engines, both free:

* ``basic`` (default) — a plain HTTP GET. Fast and covers static careers pages
  and embedded Greenhouse/Lever/Ashby boards, which is most of them.
* ``playwright`` (optional) — renders the page in a real headless Chromium for
  sites that build their job list with JavaScript. Runs locally on your machine;
  no service, no token, no cost. Only used when you ask for it.

The whole test suite runs offline from a saved sample, so neither engine is
required to develop or test.
"""

from __future__ import annotations

from pathlib import Path

from . import config


def fetch(url: str, render: bool = False) -> tuple[str, str]:
    """Return (html, engine). Set render=True to render JS via local Playwright."""
    if render:
        html = _playwright(url)
        if html:
            return html, "playwright"
    return _basic(url), "basic"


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


def _playwright(url: str) -> str:
    """Render a JS-heavy page in headless Chromium. Free/local; '' if unavailable."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(user_agent=config.USER_AGENT)
            page.goto(url, wait_until="networkidle", timeout=30_000)
            html = page.content()
            browser.close()
            return html
    except Exception:  # noqa: BLE001 — let the caller fall back to basic
        return ""


def fetch_from_file(path: str | Path) -> str:
    """Load saved HTML — used by tests and the bundled offline demo."""
    return Path(path).read_text(encoding="utf-8")
