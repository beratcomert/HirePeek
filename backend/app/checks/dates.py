from __future__ import annotations

import re

import dateparser

from app.checks.base import Check, CheckOutcome
from app.domain.document import ParsedDocument

PRESENT_WORDS = (
    "present",
    "current",
    "now",
    "devam",
    "halen",
    "hâlen",
    "günümüz",
    "gunumuz",
)

MONTHS = (
    # Yeni dil eklerken ay adlarını buraya ekle.
    "ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz",
    "ağustos", "eylül", "ekim", "kasım", "aralık",
    "oca", "şub", "nis", "haz", "tem", "ağu", "eyl", "eki", "kas", "ara",
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december",
    "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sept", "sep", "oct", "nov", "dec",
)

# Uzun varyantlar önce denenmeli ("september" > "sep").
_MONTH = "(?:" + "|".join(sorted(MONTHS, key=len, reverse=True)) + ")"
# Ay ile yıl arasında yalnızca boşluk kabul edilir; satır sonu geçilirse
# önceki satırın son kelimesi ay sanılabilir.
_TERM = rf"(?:{_MONTH}[ \t]+\d{{4}}|\d{{1,2}}[./]\d{{4}}|\d{{4}})"
_PRESENT = "|".join(PRESENT_WORDS)

RANGE_RE = re.compile(
    rf"\b({_TERM})[ \t]*[-–—][ \t]*({_TERM}|{_PRESENT})\b",
    re.IGNORECASE,
)

MIN_EXPECTED_RANGES = 2
DATEPARSER_SETTINGS = {"PREFER_DAY_OF_MONTH": "first", "REQUIRE_PARTS": ["year"]}


class DateRangeCheck(Check):
    name = "date_ranges"
    dimension = "dates"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        text = doc.naive_text or doc.layout_text
        matches = RANGE_RE.findall(text)

        parsed, unparsed = [], 0
        for start_raw, end_raw in matches:
            start = self._normalize(start_raw)
            if not start:
                unparsed += 1
                continue
            end = "present" if self._is_present(end_raw) else self._normalize(end_raw)
            if not end:
                unparsed += 1
                continue
            parsed.append({"start": start, "end": end})

        if not matches:
            return CheckOutcome(
                score=0,
                issues=[
                    (
                        "high",
                        "Hiçbir tarih aralığı ayrıştırılamadı. ATS deneyim süresini "
                        "hesaplayamaz — tarihleri 'Oca 2022 - Mar 2024' biçiminde, "
                        "kısa çizgi ile yaz.",
                    )
                ],
                detected={"date_ranges": []},
            )

        score = 100 * len(parsed) / len(matches)
        issues = []
        if unparsed:
            issues.append(
                (
                    "medium",
                    f"{unparsed} tarih aralığı okunabildi ama net bir başlangıç/bitiş "
                    "tarihine çevrilemedi. Ay ve yılı birlikte kullan.",
                )
            )
        if len(parsed) < MIN_EXPECTED_RANGES:
            issues.append(
                (
                    "medium",
                    "Çok az tarih aralığı bulundu. Her deneyim ve eğitim kaydına "
                    "başlangıç-bitiş tarihi ekle.",
                )
            )

        return CheckOutcome(
            score=score,
            issues=issues,
            detected={"date_ranges": parsed},
        )

    def _is_present(self, token: str) -> bool:
        return token.strip().lower() in PRESENT_WORDS

    def _normalize(self, token: str) -> str | None:
        token = token.strip()
        if re.fullmatch(r"\d{4}", token):
            return token
        parsed = dateparser.parse(
            token, languages=["tr", "en"], settings=DATEPARSER_SETTINGS
        )
        return parsed.strftime("%Y-%m") if parsed else None
