"""job-radar — Streamlit app.

    streamlit run app.py

Point it at a company's careers page; it extracts every open role and scores
your fit. 100% free — no API key, no credits. Optionally renders JavaScript
pages with local Playwright.
"""

from __future__ import annotations

import csv
import html
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import streamlit as st  # noqa: E402

from job_radar import pipeline  # noqa: E402
from job_radar.models import Profile  # noqa: E402

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "samples" / "sample_careers.html"

# Real company boards that work with the free fetcher (static Greenhouse HTML).
EXAMPLES = {
    "GitLab": "https://boards.greenhouse.io/gitlab",
    "Vercel": "https://boards.greenhouse.io/vercel",
    "Anthropic": "https://boards.greenhouse.io/anthropic",
}

st.set_page_config(page_title="job-radar — rank any careers page by your fit", page_icon="📡", layout="wide")
st.markdown(f"<style>{(HERE / 'static' / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def hero() -> None:
    st.markdown(
        """
        <div class="jr-hero">
          <div class="jr-badge"><span class="dot"></span> free · no signup · no api key</div>
          <h1>📡 job-radar</h1>
          <p class="lead">A company's careers page has 40 jobs. <b>Which few are right for you?</b></p>
          <p class="sub">Paste the careers-page link. job-radar reads every posting on it and ranks them by how
          well they match your profile — so you read the handful that fit, not all forty.</p>
          <div class="jr-flow">
            <div class="jr-flow-box">
              <div class="t">📄 Paste a careers-page URL</div>
              <div class="d">e.g. a company's "Jobs" page — often 30–50 listings</div>
            </div>
            <div class="jr-flow-arrow">→</div>
            <div class="jr-flow-box out">
              <div class="t">🎯 Get your ranked shortlist</div>
              <div class="d">each role scored 0–100 for <i>you</i>, with a one-line reason</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar() -> tuple[Profile, bool, int, str]:
    with st.sidebar:
        st.markdown("## 🧭 Your profile")
        roles = st.text_area(
            "Target roles (one per line)",
            "software engineer\nbackend engineer\ndata engineer\nengineering manager\nproduct manager",
        )
        skills = st.text_area("Skills (one per line)", "python\ntypescript\nreact\ngo\nsql\ndocker")
        seniority = st.number_input("Years of experience", min_value=0, max_value=40, value=3)
        st.divider()
        st.markdown("## 🎚️ Filters")
        min_fit = st.slider("Minimum fit score", 0, 100, 0, step=5)
        keyword = st.text_input("Filter titles", placeholder="e.g. python, remote, senior")
        st.divider()
        render_js = st.toggle(
            "Render JavaScript (slower)",
            help="Use local headless Chromium (Playwright) for pages that build their "
            "job list with JavaScript. Free — runs on your machine, no service.",
        )
    profile = Profile(
        target_roles=[r.strip() for r in roles.splitlines() if r.strip()],
        skills=[s.strip() for s in skills.splitlines() if s.strip()],
        seniority_years=int(seniority),
    )
    return profile, render_js, min_fit, keyword.strip().lower()


def run_scan(target: str, profile: Profile, render_js: bool) -> None:
    """Fetch + score, storing the result in session state (survives filter reruns)."""
    try:
        if target == "__sample__":
            result = pipeline.scan_html(SAMPLE.read_text(encoding="utf-8"), "sample careers page", profile)
            label = "sample page"
        else:
            with st.spinner("Fetching and extracting roles…"):
                result = pipeline.scan(target, profile, render=render_js)
            label = target
        st.session_state.result = result
        st.session_state.source = label
    except Exception as exc:  # noqa: BLE001
        st.session_state.result = None
        st.session_state.error = f"Couldn't scan that page: {exc}"


def run_many(urls: list[str], profile: Profile, render_js: bool) -> None:
    """Scan several companies at once into one merged, ranked shortlist."""
    try:
        with st.spinner(f"Scanning {len(urls)} companies…"):
            result = pipeline.scan_many(urls, profile, render=render_js)
        st.session_state.result = result
        st.session_state.source = f"{len(urls)} companies"
        st.session_state.error = None
    except Exception as exc:  # noqa: BLE001
        st.session_state.result = None
        st.session_state.error = f"Couldn't scan those pages: {exc}"


def card_html(role) -> str:
    # A title that matches a target role (>=55) is a strong fit → green.
    tier = "high" if role.fit_score >= 55 else "med" if role.fit_score >= 30 else "low"
    title = html.escape(role.title)
    why = html.escape(role.fit_why)
    url = html.escape(role.url, quote=True)
    link = (
        f'<a class="jr-title" href="{url}" target="_blank" rel="noopener">{title} <span class="arw">↗</span></a>'
        if role.url
        else f'<span class="jr-title">{title}</span>'
    )
    chips = ""
    if role.company:
        chips += f'<span class="jr-chip co">🏢 {html.escape(role.company)}</span>'
    if role.location:
        chips += f'<span class="jr-chip">📍 {html.escape(role.location)}</span>'
    meta = f'<div class="jr-meta">{chips}</div>' if chips else ""
    return (
        f'<div class="jr-card"><div class="jr-score {tier}">{role.fit_score}</div>'
        f'<div class="jr-body">{link}{meta}<div class="jr-why">{why}</div></div></div>'
    )


def results_csv(roles) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["fit_score", "company", "title", "location", "url", "why"])
    for r in roles:
        w.writerow([r.fit_score, r.company, r.title, r.location, r.url, r.fit_why])
    return buf.getvalue()


def show_results(min_fit: int, keyword: str) -> None:
    result = st.session_state.get("result")
    if st.session_state.get("error") and result is None:
        st.error(st.session_state.error)
        return
    if result is None:
        st.markdown(
            """
            <div class="jr-empty">
              <h3>Try it in one click 👇</h3>
              <p>Not sure what to paste? Hit a sample company above (like <b>GitLab</b>) and watch job-radar
              pull its live openings and rank them for the profile in the sidebar. Then edit your target
              roles &amp; skills on the left and re-run to see the ranking change to <i>you</i>.</p>
              <div class="hint">↑ Click GitLab, Vercel, or Anthropic to see it work — no setup needed.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    roles = [r for r in result.roles if r.fit_score >= min_fit]
    if keyword:
        roles = [r for r in roles if keyword in r.title.lower()]
    strong = sum(r.fit_score >= 55 for r in result.roles)

    src = html.escape(st.session_state.get("source", ""))
    st.markdown(
        f'<div class="jr-summary">'
        f'<span class="jr-pill"><span class="n">{len(roles)}</span> shown</span>'
        f'<span class="jr-pill"><span class="n">{result.count}</span> found</span>'
        f'<span class="jr-pill"><span class="n">{strong}</span> strong fits</span>'
        f'<span class="jr-pill muted">via {result.engine}</span>'
        f'<span class="jr-pill muted">{src}</span></div>',
        unsafe_allow_html=True,
    )

    if not roles:
        st.info("No roles match these filters. Lower the minimum score or clear the keyword.")
        return

    st.download_button("⬇ Download as CSV", results_csv(roles), file_name="job-radar.csv", mime="text/csv")
    st.markdown('<div class="jr-list">' + "".join(card_html(r) for r in roles) + "</div>", unsafe_allow_html=True)


# ── Layout ──────────────────────────────────────────────────────────────────
hero()
profile, render_js, min_fit, keyword = sidebar()

c1, c2 = st.columns([5, 1])
url = c1.text_input(
    "Careers page URL",
    placeholder="https://company.com/careers   (paste several to compare)",
    label_visibility="collapsed",
)
scan_clicked = c2.button("Scan", type="primary", use_container_width=True)

st.markdown('<div class="jr-label">Or try a sample —</div>', unsafe_allow_html=True)
cols = st.columns(len(EXAMPLES) + 1)
for col, (name, ex_url) in zip(cols, EXAMPLES.items(), strict=False):
    if col.button(name, use_container_width=True):
        run_scan(ex_url, profile, render_js)
if cols[-1].button("⚡ Compare all 3", use_container_width=True):
    run_many(list(EXAMPLES.values()), profile, render_js)

if scan_clicked and url:
    urls = pipeline.parse_urls(url)
    run_many(urls, profile, render_js) if len(urls) > 1 else run_scan(url, profile, render_js)
elif scan_clicked:
    st.warning("Enter a careers URL, or click a sample company.")

show_results(min_fit, keyword)
