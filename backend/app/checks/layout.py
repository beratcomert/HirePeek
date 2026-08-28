from __future__ import annotations

import difflib
import re

from app.checks.base import Check, CheckOutcome
from app.domain.document import ParsedDocument

MIN_BLOCKS_PER_COLUMN = 3
LEFT_EDGE = 0.8
RIGHT_EDGE = 1.2
DIVERGENCE_FLOOR = 0.60


def _lines(text: str) -> list[str]:
    return [
        re.sub(r"\s+", " ", line).strip().lower()
        for line in text.splitlines()
        if line.strip()
    ]


class MultiColumnCheck(Check):
    name = "multi_column"
    dimension = "layout"
    weight = 2.0

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        if not doc.has_layout_geometry:
            return CheckOutcome(score=100)

        multicol_pages = []
        for page in doc.pages:
            mid = page.width / 2
            left = sum(1 for b in page.blocks if b.x0 < mid * LEFT_EDGE)
            right = sum(1 for b in page.blocks if b.x0 > mid * RIGHT_EDGE)
            if left >= MIN_BLOCKS_PER_COLUMN and right >= MIN_BLOCKS_PER_COLUMN:
                multicol_pages.append(page.number)

        if not multicol_pages:
            return CheckOutcome(score=100)

        pages = ", ".join(str(n) for n in multicol_pages)
        return CheckOutcome(
            score=35,
            issues=[
                (
                    "high",
                    f"Çok kolonlu düzen tespit edildi (sayfa: {pages}). Düz metin "
                    "çıkarımında kolonlar birbirine karışır ve cümle sırası bozulur. "
                    "Tek kolonlu bir düzene geç.",
                )
            ],
        )


class ReadingOrderCheck(Check):
    """Diff testi: naif parser'ın metni, layout-aware metinden ne kadar sapıyor."""

    name = "reading_order"
    dimension = "layout"
    weight = 2.0

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        layout_lines = _lines(doc.layout_text)
        naive_lines = _lines(doc.naive_text)

        if not layout_lines or not naive_lines:
            return CheckOutcome(score=100)

        ratio = difflib.SequenceMatcher(None, layout_lines, naive_lines).ratio()
        if ratio >= DIVERGENCE_FLOOR:
            return CheckOutcome(score=round(100 * ratio))

        return CheckOutcome(
            score=round(100 * ratio),
            issues=[
                (
                    "high",
                    f"Basit bir ATS'in okuduğu metin, görsel sıralamadan %"
                    f"{round((1 - ratio) * 100)} sapıyor. CV'n düzene bağımlı — "
                    "aşağıdaki 'ATS Görünümü' panelinde bozulmayı görebilirsin.",
                )
            ],
        )


class TableCheck(Check):
    name = "tables"
    dimension = "layout"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        if not doc.table_texts:
            return CheckOutcome(score=100)

        chars = sum(len(t) for t in doc.table_texts)
        body = len(doc.naive_text.strip())
        share = chars / max(chars + body, 1)

        severity = "high" if share > 0.25 else "medium"
        return CheckOutcome(
            score=max(0, round(100 - share * 160)),
            issues=[
                (
                    severity,
                    f"İçeriğin bir kısmı tablo hücrelerine gömülü "
                    f"({len(doc.table_texts)} hücre). Çoğu ATS tablo içeriğini "
                    "atlar veya sırasını bozar — düz paragraflara taşı.",
                )
            ],
        )


class TextBoxCheck(Check):
    name = "text_boxes"
    dimension = "layout"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        if not doc.textbox_texts:
            return CheckOutcome(score=100)

        return CheckOutcome(
            score=30,
            issues=[
                (
                    "high",
                    f"{len(doc.textbox_texts)} adet metin kutusu (text box) bulundu. "
                    "Bunlar belge gövdesinin dışında kalır ve ATS tarafından çoğunlukla "
                    "tamamen atlanır.",
                )
            ],
        )
