"""job-radar — Streamlit app.

    streamlit run app.py

Point it at a company's careers page; it extracts every open role and scores
your fit. 100% free — no API key, no credits. Optionally renders JavaScript
pages with local Playwright.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import streamlit as st  # noqa: E402

from job_radar import pipeline  # noqa: E402
from job_radar.models import Profile  # noqa: E402

SAMPLE = Path(__file__).resolve().parent / "samples" / "sample_careers.html"

st.set_page_config(page_title="job-radar", page_icon="📡", layout="wide")

st.title("📡 job-radar")
st.markdown(
    "**Point it at any company's careers page — get every open role, ranked by *your* fit.** "
    "100% free — no key, no signup, no credits."
)

with st.sidebar:
    st.header("Your profile")
    roles_text = st.text_area(
        "Target roles (one per line)", "data engineer\nmachine learning engineer\nautomation"
    )
    skills_text = st.text_area("Skills (one per line)", "python\nsql\ndocker\nairflow\nfastapi")
    seniority = st.number_input("Years of experience", min_value=0, max_value=40, value=3)
    profile = Profile(
        target_roles=[r.strip() for r in roles_text.splitlines() if r.strip()],
        skills=[s.strip() for s in skills_text.splitlines() if s.strip()],
        seniority_years=int(seniority),
    )
    render_js = st.toggle(
        "Render JavaScript (slower)",
        help="Use local headless Chromium (Playwright) for pages that build their "
        "job list with JavaScript. Free — runs on your machine, no service.",
    )

col1, col2 = st.columns([4, 1])
url = col1.text_input("Careers page URL", placeholder="https://company.com/careers")
use_sample = col2.toggle("Demo", help="Run on a bundled sample page — no network needed.")

if st.button("Scan", type="primary") or use_sample:
    try:
        if use_sample:
            result = pipeline.scan_html(
                SAMPLE.read_text(encoding="utf-8"), "https://acme.example/careers", profile
            )
        elif url:
            with st.spinner("Fetching and extracting roles…"):
                result = pipeline.scan(url, profile, render=render_js)
        else:
            st.warning("Enter a careers URL or switch on Demo.")
            st.stop()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Couldn't scan that page: {exc}")
        st.stop()

    if not result.roles:
        st.info(
            "No roles found. Some sites build their job list with JavaScript — "
            "turn on **Render JavaScript** in the sidebar and scan again."
        )
    else:
        st.success(f"Found **{result.count}** roles via `{result.engine}`, ranked by fit.")
        for r in result.roles:
            fit = "🟢" if r.fit_score >= 60 else "🟡" if r.fit_score >= 35 else "⚪"
            title = f"[{r.title}]({r.url})" if r.url else r.title
            loc = f" · {r.location}" if r.location else ""
            st.markdown(
                f"**{fit} {r.fit_score}/100 — {title}**{loc}  \n<sub>{r.fit_why}</sub>",
                unsafe_allow_html=True,
            )
