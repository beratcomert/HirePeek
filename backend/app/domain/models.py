from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low"]

SEVERITY_ORDER: dict[str, int] = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class Issue(BaseModel):
    severity: Severity
    message: str
    dimension: str


class DateRange(BaseModel):
    start: str
    end: str


class Detected(BaseModel):
    email: str | None = None
    phone: str | None = None
    links: list[str] = Field(default_factory=list)
    sections_found: list[str] = Field(default_factory=list)
    date_ranges: list[DateRange] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    overall_score: int
    scores: dict[str, int]
    issues: list[Issue]
    detected: Detected
    ats_view: str
