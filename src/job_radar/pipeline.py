"""Tie fetch -> extract -> score into one call, for one or many companies."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from . import extract, fetch, score
from .models import ExtractResult, Profile

# ATS hosts that put the company in the URL path rather than the domain.
_ATS_HOSTS = ("greenhouse.io", "lever.co", "ashbyhq.com", "myworkdayjobs.com", "workable.com")


def company_from_url(url: str) -> str:
    """Best-effort friendly company name from a careers URL."""
    parsed = urlparse(url if "//" in url else "https://" + url)
    host = parsed.netloc.lower()
    if any(h in host for h in _ATS_HOSTS):
        parts = [p for p in parsed.path.split("/") if p]
        if parts:
            return parts[0].replace("-", " ").title()
    label = host.replace("www.", "").split(".")[0]
    return label.title() if label else url


def scan(url: str, profile: Profile | None = None, render: bool = False) -> ExtractResult:
    html, engine = fetch.fetch(url, render=render)
    return _from_html(html, url, engine, profile)


def scan_html(html: str, url: str, profile: Profile | None = None) -> ExtractResult:
    """Same pipeline, but on already-fetched HTML (tests / offline demo)."""
    return _from_html(html, url, "basic", profile)


def scan_many(urls: list[str], profile: Profile | None = None, render: bool = False) -> ExtractResult:
    """Scan several careers pages and merge into one ranked, de-duplicated list.

    Each role is tagged with its company so a combined shortlist stays legible.
    A page that fails to fetch is skipped rather than failing the whole run.
    """
    roles = []
    engines = set()
    errors = []
    for url in urls:
        try:
            res = scan(url, profile=None, render=render)
        except Exception as exc:  # noqa: BLE001 — one bad page shouldn't sink the batch
            errors.append(f"{company_from_url(url)}: {exc}")
            continue
        company = company_from_url(url)
        for role in res.roles:
            role.company = company
            roles.append(role)
        engines.add(res.engine)

    seen: set[tuple[str, str]] = set()
    deduped = []
    for role in roles:
        key = (role.company.lower(), role.title.lower())
        if key in seen:
            continue
        seen.add(key)
        deduped.append(role)

    if profile is not None:
        deduped = score.score_all(deduped, profile)

    return ExtractResult(
        source_url=f"{len(urls)} companies",
        engine="+".join(sorted(engines)) or "basic",
        roles=deduped,
        errors=errors,
    )


def _from_html(html: str, url: str, engine: str, profile: Profile | None) -> ExtractResult:
    roles = extract.extract_roles(html, base_url=url)
    if profile is not None:
        roles = score.score_all(roles, profile)
    return ExtractResult(source_url=url, engine=engine, roles=roles)


def parse_urls(text: str) -> list[str]:
    """Split a text box into URLs (newlines, commas, or spaces)."""
    return [u for u in re.split(r"[\s,]+", text.strip()) if u]
