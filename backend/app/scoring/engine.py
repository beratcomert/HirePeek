from __future__ import annotations

from typing import Any

from app.checks import Check, discover_checks
from app.config import DIMENSION_WEIGHTS
from app.domain.document import ParsedDocument
from app.domain.models import (
    SEVERITY_ORDER,
    AnalysisResponse,
    DateRange,
    Detected,
    Issue,
)


class ScoringEngine:
    def __init__(self, checks: list[Check] | None = None) -> None:
        self.checks = checks if checks is not None else discover_checks()

    def analyze(self, doc: ParsedDocument) -> AnalysisResponse:
        dimension_scores: dict[str, list[tuple[float, float]]] = {}
        issues: list[Issue] = []
        detected: dict[str, Any] = {}
        cap = 100.0

        for check in self.checks:
            outcome = check.run(doc)
            dimension_scores.setdefault(check.dimension, []).append(
                (outcome.score, check.weight)
            )
            issues.extend(
                Issue(severity=sev, message=msg, dimension=check.dimension)
                for sev, msg in outcome.issues
            )
            detected.update(outcome.detected)
            if outcome.overall_cap is not None:
                cap = min(cap, outcome.overall_cap)

        scores = {
            dimension: _weighted_average(entries)
            for dimension, entries in dimension_scores.items()
        }
        overall = min(_overall(scores), cap)

        issues.sort(key=lambda i: SEVERITY_ORDER[i.severity])

        return AnalysisResponse(
            overall_score=round(overall),
            scores={k: round(v) for k, v in sorted(scores.items())},
            issues=issues,
            detected=_build_detected(detected),
            ats_view=doc.naive_text,
        )


def _weighted_average(entries: list[tuple[float, float]]) -> float:
    total_weight = sum(w for _, w in entries)
    if total_weight == 0:
        return 0.0
    return sum(score * weight for score, weight in entries) / total_weight


def _overall(scores: dict[str, float]) -> float:
    weights = {d: DIMENSION_WEIGHTS[d] for d in scores if d in DIMENSION_WEIGHTS}
    total = sum(weights.values())
    if total == 0:
        return 0.0
    return sum(scores[d] * w for d, w in weights.items()) / total


def _build_detected(raw: dict[str, Any]) -> Detected:
    return Detected(
        email=raw.get("email"),
        phone=raw.get("phone"),
        links=raw.get("links", []),
        sections_found=raw.get("sections_found", []),
        date_ranges=[DateRange(**r) for r in raw.get("date_ranges", [])],
    )
