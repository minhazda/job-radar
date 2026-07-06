"""Environment configuration."""

from __future__ import annotations

import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
USER_AGENT = "Mozilla/5.0 (compatible; job-radar/0.1; +https://github.com/minhazda/job-radar)"
