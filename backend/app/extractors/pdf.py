from __future__ import annotations

import io

import fitz
from pdfminer.high_level import extract_text as pdfminer_text

from app.core.errors import DocumentParseError
from app.domain.document import Page, ParsedDocument, TextBlock
from app.extractors.base import Extractor

_TEXT_BLOCK = 0


class PdfExtractor(Extractor):
    source_format = "pdf"
    extensions = (".pdf",)
    content_types = ("application/pdf",)

    def extract(self, data: bytes) -> ParsedDocument:
        try:
            doc = fitz.open(stream=data, filetype="pdf")
        except Exception as exc:
            raise DocumentParseError(f"PDF açılamadı, dosya bozuk olabilir: {exc}") from exc

        try:
            pages = [self._page(page, i) for i, page in enumerate(doc)]
        except Exception as exc:
            raise DocumentParseError(f"PDF içeriği okunamadı: {exc}") from exc
        finally:
            doc.close()

        layout_text = "\n".join(p.text for page in pages for p in page.blocks)

        # Naif ATS'in gördüğü metin: layout bilgisi olmadan lineer çıkarım.
        try:
            naive_text = pdfminer_text(io.BytesIO(data)) or ""
        except Exception:
            naive_text = layout_text

        return ParsedDocument(
            source_format=self.source_format,
            layout_text=layout_text,
            naive_text=naive_text,
            pages=pages,
            has_layout_geometry=True,
        )

    def _page(self, page: fitz.Page, index: int) -> Page:
        blocks = [
            TextBlock(text=b[4].strip(), x0=b[0], y0=b[1], x1=b[2], y1=b[3])
            for b in page.get_text("blocks")
            if len(b) > 6 and b[6] == _TEXT_BLOCK and b[4].strip()
        ]
        return Page(
            number=index + 1,
            width=page.rect.width,
            height=page.rect.height,
            blocks=blocks,
        )
