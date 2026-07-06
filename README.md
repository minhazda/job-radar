# 📡 job-radar

**Point it at any company's careers page — get every open role, ranked by *your* fit. Free, no signup.**

Job seekers waste hours opening careers pages one posting at a time to figure out which roles are even worth reading. job-radar does it in one shot: paste a careers URL, and it extracts every listing and scores each against your profile with a transparent rule engine — so you skim a ranked shortlist with a one-line "why" instead of 40 raw links.

Built on [**Firecrawl**](https://github.com/firecrawl/firecrawl) (~145k⭐) for JS-heavy pages, with a free built-in fetcher so the whole thing runs at **$0** and with no API key.

[![CI](https://github.com/minhazda/job-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/minhazda/job-radar/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.11+-blue) ![Tests](https://img.shields.io/badge/tests-6%20passing-brightgreen) ![Cost](https://img.shields.io/badge/no%20key%20needed-%240-brightgreen)

![job-radar ranking roles from a careers page by fit, each with a plain-English reason.](docs/demo.png)

---

## Who it's for

- **Job seekers** triaging many companies fast — see the roles that fit *you* first, not alphabetically.
- **Recruiters / sourcers** pulling a company's live openings into a structured list.
- Anyone who wants a **transparent** fit score they can trust, not a black-box match.

## Try it

**Run locally (30 seconds, no key):**

```bash
git clone https://github.com/minhazda/job-radar.git
cd job-radar
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Flip the **Demo** toggle to see it work on a bundled sample page with no network, or paste a real careers URL. Set your target roles/skills in the sidebar and the ranking updates to you.

**Deploy your own live copy free:** push your fork and click *New app* on [Streamlit Community Cloud](https://share.streamlit.io) pointing at `app.py` — no server needed.

---

## How it works

```mermaid
flowchart LR
    U[Careers URL] --> F[fetch.py<br/>Firecrawl if keyed,<br/>free fetcher otherwise]
    F --> E[extract.py<br/>find real job links,<br/>drop nav/boilerplate]
    E --> S[score.py<br/>transparent fit score + why]
    S --> UI[ranked roles<br/>🟢🟡⚪ score + reason]
```

- **Fetch** — Firecrawl handles JavaScript-rendered and anti-bot pages when `FIRECRAWL_API_KEY` is set; otherwise a plain HTTP fetch covers static pages and embedded Greenhouse/Lever/Ashby boards. The app never hard-fails on a missing key.
- **Extract** — reads the page's links and keeps the ones that are actually job postings (a role-title in the text *and* a job-like destination), resolves relative URLs, pulls a location when it's nearby, and de-duplicates. Navigation and boilerplate ("View all jobs", "Life at Acme") are dropped.
- **Score** — each title is scored 0–100 against your profile: a target-role match weighs heaviest, skill mentions add to it, and roles above your seniority are down-weighted. Every score carries a plain-English reason, because you're the one deciding whether to apply.

## Why it's built this way

- **Free and keyless by default.** The core loop costs nothing; Firecrawl is an optional upgrade for hard pages, not a requirement — so anyone can run it and the demo works offline.
- **Transparent scoring, not a model.** No training data, no black box: edit your profile and the ranking changes instantly, and every rank is explainable.
- **Honest about limits.** Some sites load jobs entirely via JavaScript; without a Firecrawl key those return nothing, and the app says so rather than pretending.

## Test

```bash
PYTHONPATH=src pytest        # 6 tests: extraction (real vs nav), scoring, full pipeline — offline, $0
```

## Layout

```
app.py                 Streamlit UI (deploy this)
src/job_radar/
  fetch.py             URL -> HTML (Firecrawl or free fetcher)
  extract.py           HTML -> real job roles (drops nav/boilerplate)
  score.py             transparent 0-100 fit score + why
  pipeline.py          fetch -> extract -> score
  models.py            Pydantic Role / Profile / ExtractResult
samples/               a saved careers page for tests + the offline demo
tests/                 6 tests, no network, no key
```

---

*Built by [MD Minhazur Rahman](https://github.com/minhazda). Uses [Firecrawl](https://github.com/firecrawl/firecrawl) for fetching — all trademarks belong to their owners. Respect sites' terms and scrape responsibly.*
