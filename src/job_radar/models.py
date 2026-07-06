"""Typed contracts."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Profile(BaseModel):
    target_roles: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    seniority_years: int = 3


class Role(BaseModel):
    title: str
    url: str = ""
    location: str = ""
    company: str = ""
    fit_score: int = 0
    fit_why: str = ""


class ExtractResult(BaseModel):
    source_url: str
    engine: str  # "basic" (HTTP) or "playwright" (rendered JS)
    roles: list[Role]
    errors: list[str] = Field(default_factory=list)  # pages that failed in a multi-scan

    @property
    def count(self) -> int:
        return len(self.roles)
