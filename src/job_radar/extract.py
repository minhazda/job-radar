"""Extract job roles from a careers page.

Deterministic and free: it reads the page's links and keeps the ones that look
like real job postings (a role-title in the text and a job-like destination),
resolving relative URLs and de-duplicating. This handles the common case —
careers pages and embedded Greenhouse/Lever/Ashby boards — with no API key.
"""

from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .models import Role

# Words that signal a job title (not navigation).
ROLE_WORDS = {
    "engineer",
    "developer",
    "manager",
    "analyst",
    "scientist",
    "designer",
    "lead",
    "architect",
    "consultant",
    "specialist",
    "administrator",
    "director",
    "coordinator",
    "officer",
    "associate",
    "intern",
    "technician",
    "marketer",
    "writer",
    "recruiter",
    "accountant",
    "product",
    "data",
    "software",
    "devops",
    "sre",
    "qa",
    "support",
    "sales",
    "researcher",
    "strategist",
    "operations",
}

# Destinations that look like an individual posting.
JOB_URL_HINTS = (
    "/job",
    "/jobs/",
    "/careers/",
    "/career/",
    "/position",
    "/opening",
    "/vacanc",
    "greenhouse.io",
    "lever.co",
    "ashbyhq",
    "myworkdayjobs",
    "/apply",
    "/gh_jrs",
)

# Obvious non-jobs to drop even if they contain a role word.
STOP_PHRASES = {"all jobs", "view all", "see all", "life at", "why join", "benefits", "our team"}


def extract_roles(html: str, base_url: str = "") -> list[Role]:
    soup = BeautifulSoup(html, "html.parser")
    seen: set[tuple[str, str]] = set()
    roles: list[Role] = []

    for a in soup.select("a[href]"):
        text = re.sub(r"\s+", " ", a.get_text(" ", strip=True)).strip()
        href = a.get("href", "").strip()
        if not text or not href or href.startswith("#"):
            continue
        if not _looks_like_role(text, href):
            continue

        url = urljoin(base_url, href) if base_url else href
        key = (text.lower(), url)
        if key in seen:
            continue
        seen.add(key)
        roles.append(Role(title=text, url=url, location=_nearby_location(a)))

    return roles


def _looks_like_role(text: str, href: str) -> bool:
    low = text.lower()
    if any(p in low for p in STOP_PHRASES):
        return False
    words = re.findall(r"[a-z]+", low)
    if not (2 <= len(words) <= 9):
        return False
    if not any(w in ROLE_WORDS for w in words):
        return False
    # Keep it if the title has a role word AND the link looks job-like, or the
    # title is clearly a multi-word job title even on a generic href.
    job_like = any(h in href.lower() for h in JOB_URL_HINTS)
    return job_like or len(words) >= 2


def _nearby_location(anchor) -> str:
    """Best-effort: a sibling/parent snippet that looks like a location."""
    container = anchor.find_parent(["li", "div", "tr"]) or anchor.parent
    if not container:
        return ""
    text = re.sub(r"\s+", " ", container.get_text(" ", strip=True))
    m = re.search(r"\b(Remote|Hybrid|On-?site)\b", text, re.IGNORECASE)
    return m.group(0) if m else ""
