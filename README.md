# 📡 job-radar

**Point it at any company's careers page — get every open role, ranked by *your* fit. Free, no signup.**

Job seekers waste hours opening careers pages one posting at a time to figure out which roles are even worth reading. job-radar does it in one shot: paste a careers URL, and it extracts every listing and scores each against your profile with a transparent rule engine — so you skim a ranked shortlist with a one-line "why" instead of 40 raw links.

**100% free — no API key, no signup, no credits.** A plain HTTP fetch covers static careers pages and embedded Greenhouse/Lever/Ashby boards; for JavaScript-heavy sites there's an optional, still-free path that renders the page in local headless Chromium via [Playwright](https://github.com/microsoft/playwright) (~92k⭐). Nothing ever calls a paid service.

**▶ [Try the live demo](https://huggingface.co/spaces/Minhazda/job-radar)** — no install, runs in your browser.

[![Live Demo](https://img.shields.io/badge/%E2%96%B6%20live%20demo-Hugging%20Face-ffcc4d)](https://huggingface.co/spaces/Minhazda/job-radar) [![CI](https://github.com/minhazda/job-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/minhazda/job-radar/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.11+-blue) ![Tests](https://img.shields.io/badge/tests-6%20passing-brightgreen) ![Cost](https://img.shields.io/badge/cost-%240%20forever-brightgreen)

![job-radar ranking roles from a careers page by fit — score pills, location chips, a plain-English reason per role, filters, and CSV export.](docs/demo.jpg)

**What you get:** a colour-coded fit score (0–100) with a plain-English *why* on every role · **compare several companies at once** in one merged, ranked shortlist · one-click sample companies · location + company chips · filter by minimum score or keyword · **CSV export** · a dark, focused UI and an onboarding empty-state so it's obvious what to do. No account, no key.

> **Compare mode:** paste multiple careers URLs (or hit *⚡ Compare all 3*) to rank roles across companies in a single list — see the best-fit openings everywhere at once.

![Comparing three companies at once — roles from GitLab, Vercel and Anthropic merged and ranked, each tagged with its company.](docs/compare.jpg)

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

**Deploy your own live copy free:** the repo ships a `Dockerfile` and a GitHub Action that pushes to a **Hugging Face Space** on every commit — add a Hugging Face write token as a repo secret named `HF_TOKEN` and each push auto-updates your live demo. Or run the container anywhere: `docker build -t job-radar . && docker run -p 7860:7860 job-radar`.

---

## How it works

```mermaid
flowchart LR
    U[Careers URL] --> F[fetch.py<br/>HTTP by default,<br/>local Playwright for JS]
    F --> E[extract.py<br/>find real job links,<br/>drop nav/boilerplate]
    E --> S[score.py<br/>transparent fit score + why]
    S --> UI[ranked roles<br/>🟢🟡⚪ score + reason]
```

- **Fetch** — a plain HTTP GET (free, no key) covers static pages and embedded Greenhouse/Lever/Ashby boards. For sites that render their job list with JavaScript, flip on **Render JavaScript** and it loads the page in local headless Chromium via Playwright — still free, still local, no service.
- **Extract** — reads the page's links and keeps the ones that are actually job postings (a role-title in the text *and* a job-like destination), resolves relative URLs, pulls a location when it's nearby, and de-duplicates. Navigation and boilerplate ("View all jobs", "Life at Acme") are dropped.
- **Score** — each title is scored 0–100 against your profile: a target-role match weighs heaviest, skill mentions add to it, and roles above your seniority are down-weighted. Every score carries a plain-English reason, because you're the one deciding whether to apply.

## Why it's built this way

- **Free forever, no key.** Nothing here calls a paid API. The HTTP path costs nothing; the JavaScript path uses a browser you run yourself. There is no metered service anywhere in the pipeline.
- **Transparent scoring, not a model.** No training data, no black box: edit your profile and the ranking changes instantly, and every rank is explainable.
- **Honest about limits.** Extraction is link-based, so a site that hides jobs behind heavy JavaScript needs the render toggle; the app tells you when to use it instead of silently returning nothing.

## Test

```bash
PYTHONPATH=src pytest        # 6 tests: extraction (real vs nav), scoring, full pipeline — offline, $0
```

## Layout

```
app.py                 Streamlit UI (deploy this)
src/job_radar/
  fetch.py             URL -> HTML (free HTTP; optional local Playwright for JS)
  extract.py           HTML -> real job roles (drops nav/boilerplate)
  score.py             transparent 0-100 fit score + why
  pipeline.py          fetch -> extract -> score
  models.py            Pydantic Role / Profile / ExtractResult
samples/               a saved careers page for tests + the offline demo
tests/                 6 tests, no network, no key
```

---

*Built by [MD Minhazur Rahman](https://github.com/minhazda). Optional JavaScript rendering uses [Playwright](https://github.com/microsoft/playwright) locally — no paid services anywhere. Respect sites' terms and scrape responsibly.*
