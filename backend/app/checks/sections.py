from __future__ import annotations

import re

from app.checks.base import Check, CheckOutcome
from app.domain.document import ParsedDocument
from app.text import fold

# Yeni dil / başlık varyantı eklemek için sadece bu sözlüğü genişlet.
# Karşılaştırma `fold()` üzerinden yapıldığı için aksan varyantını yazmaya gerek yok.
SECTION_HEADINGS: dict[str, tuple[str, ...]] = {
    "experience": (
        "deneyim",
        "iş deneyimi",
        "çalışma deneyimi",
        "profesyonel deneyim",
        "experience",
        "work experience",
        "professional experience",
        "employment history",
    ),
    "education": ("eğitim", "öğrenim", "education", "academic background"),
    "skills": (
        "yetenekler",
        "beceriler",
        "yetkinlikler",
        "skills",
        "technical skills",
        "core competencies",
    ),
    "summary": (
        "özet",
        "hakkımda",
        "profil",
        "summary",
        "about",
        "profile",
        "objective",
    ),
}

FOLDED_HEADINGS = {
    key: tuple(fold(v) for v in variants) for key, variants in SECTION_HEADINGS.items()
}

SECTION_LABELS = {
    "experience": "Deneyim",
    "education": "Eğitim",
    "skills": "Yetenekler",
    "summary": "Özet",
}

CRITICAL_SECTIONS = ("experience", "education")
MAX_HEADING_WORDS = 6


class SectionDetectionCheck(Check):
    name = "section_detection"
    dimension = "sections"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        candidates = self._heading_candidates(doc.naive_text or doc.layout_text)
        found = [
            key
            for key, variants in FOLDED_HEADINGS.items()
            if any(self._matches(line, variants) for line in candidates)
        ]

        score = 100 * len(found) / len(FOLDED_HEADINGS)
        missing = [k for k in FOLDED_HEADINGS if k not in found]

        issues = []
        for key in missing:
            severity = "high" if key in CRITICAL_SECTIONS else "medium"
            issues.append(
                (
                    severity,
                    f"'{SECTION_LABELS[key]}' bölüm başlığı bulunamadı. ATS bu bölümü "
                    "ayrı bir alan olarak çıkaramaz — başlığı düz metin olarak ve tek "
                    "satırda yaz.",
                )
            )

        return CheckOutcome(
            score=score,
            issues=issues,
            detected={"sections_found": found},
        )

    def _heading_candidates(self, text: str) -> list[str]:
        lines = []
        for raw in text.splitlines():
            line = re.sub(r"[^\w\s]", " ", fold(raw), flags=re.UNICODE)
            line = re.sub(r"\s+", " ", line).strip()
            if line and len(line.split()) <= MAX_HEADING_WORDS:
                lines.append(line)
        return lines

    def _matches(self, line: str, variants: tuple[str, ...]) -> bool:
        return any(line == v or line.startswith(v + " ") for v in variants)
