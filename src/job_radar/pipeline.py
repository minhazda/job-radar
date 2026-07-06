"""Tie fetch -> extract -> score into one call."""

from __future__ import annotations

from . import extract, fetch, score
from .models import ExtractResult, Profile


def scan(url: str, profile: Profile | None = None, prefer_firecrawl: bool = True) -> ExtractResult:
    html, engine = fetch.fetch(url, prefer_firecrawl=prefer_firecrawl)
    return _from_html(html, url, engine, profile)


def scan_html(html: str, url: str, profile: Profile | None = None) -> ExtractResult:
    """Same pipeline, but on already-fetched HTML (tests / offline demo)."""
    return _from_html(html, url, "basic", profile)


def _from_html(html: str, url: str, engine: str, profile: Profile | None) -> ExtractResult:
    roles = extract.extract_roles(html, base_url=url)
    if profile is not None:
        roles = score.score_all(roles, profile)
    return ExtractResult(source_url=url, engine=engine, roles=roles)
