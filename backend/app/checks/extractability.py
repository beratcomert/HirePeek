from __future__ import annotations

from app.checks.base import Check, CheckOutcome
from app.domain.document import ParsedDocument

MIN_CHARS_PER_PAGE = 100
SCANNED_OVERALL_CAP = 20.0


class TextLayerCheck(Check):
    name = "text_layer"
    dimension = "extractability"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        best_text = max(doc.layout_text, doc.naive_text, key=len)
        chars_per_page = len(best_text.strip()) / doc.page_count

        if chars_per_page < MIN_CHARS_PER_PAGE:
            return CheckOutcome(
                score=0,
                issues=[
                    (
                        "critical",
                        "Belgede okunabilir metin katmanı yok — taranmış/görsel "
                        "tabanlı görünüyor. ATS hiçbir bilgini okuyamaz. "
                        "CV'yi metin olarak dışa aktar.",
                    )
                ],
                overall_cap=SCANNED_OVERALL_CAP,
            )

        if chars_per_page < MIN_CHARS_PER_PAGE * 4:
            return CheckOutcome(
                score=60,
                issues=[
                    (
                        "medium",
                        "Sayfa başına düşen metin miktarı beklenenden az — "
                        "içeriğin bir kısmı görsel olarak gömülmüş olabilir.",
                    )
                ],
            )

        return CheckOutcome(score=100)
