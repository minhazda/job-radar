"""Configuration. No API keys required — the app is free end to end."""

from __future__ import annotations

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

USER_AGENT = "Mozilla/5.0 (compatible; job-radar/0.1; +https://github.com/minhazda/job-radar)"
