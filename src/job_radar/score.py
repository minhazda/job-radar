"""Transparent fit scoring of a role title against a profile.

Every number is explainable — you're deciding whether to spend time applying,
so the ranking has to be auditable, not a black box. Titles are the signal we
have on a listing page; the score weights a target-role match heavily, adds
skill hits, and down-weights roles above your seniority.
"""

from __future__ import annotations

import re

from .models import Profile, Role

SENIOR = {"senior", "sr", "lead", "principal", "staff", "head", "director", "vp", "chief"}
JUNIOR = {"intern", "internship", "junior", "graduate", "trainee", "entry"}


def score_role(role: Role, profile: Profile) -> Role:
    title = role.title.lower()
    words = set(re.findall(r"[a-z]+", title))
    targets = [r.lower() for r in profile.target_roles]
    skills = [s.lower() for s in profile.skills]

    reasons: list[str] = []
    score = 0.0

    if any(t in title for t in targets):
        score += 55
        reasons.append("title matches a target role")
    elif {w for t in targets for w in t.split() if len(w) > 2} & words:
        score += 25
        reasons.append("title overlaps your target roles")

    matched = sorted({s for s in skills if s in title}, key=len, reverse=True)
    if matched:
        score += min(len(matched), 4) / 4 * 30
        reasons.append("mentions: " + ", ".join(matched[:4]))

    if words & SENIOR and profile.seniority_years < 5:
        score -= 15
        reasons.append("senior-level — may want more years than you have")
    if words & JUNIOR and (any(t in title for t in targets) or matched):
        score += 6
        reasons.append("entry-level in your field — likely a fast win")

    role.fit_score = max(0, min(100, round(score)))
    role.fit_why = ("; ".join(reasons) or "weak title match — review before applying").capitalize()
    return role


def score_all(roles: list[Role], profile: Profile) -> list[Role]:
    scored = [score_role(r, profile) for r in roles]
    scored.sort(key=lambda r: r.fit_score, reverse=True)
    return scored
