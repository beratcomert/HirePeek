from __future__ import annotations

import io

import docx
from docx.document import Document as DocxDocument
from docx.oxml.ns import qn

from app.core.errors import DocumentParseError
from app.domain.document import ParsedDocument
from app.extractors.base import Extractor


class DocxExtractor(Extractor):
    source_format = "docx"
    extensions = (".docx",)
    content_types = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    def extract(self, data: bytes) -> ParsedDocument:
        try:
            document = docx.Document(io.BytesIO(data))
        except Exception as exc:
            raise DocumentParseError(
                f"DOCX açılamadı, dosya bozuk veya eski .doc formatında olabilir: {exc}"
            ) from exc

        paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        table_texts = self._tables(document)
        textbox_texts = self._textboxes(document)

        # Naif ATS gövde paragraflarını okur; tablo ve text box içeriğini atlar.
        naive_text = "\n".join(paragraphs)
        layout_text = "\n".join(paragraphs + table_texts + textbox_texts)

        return ParsedDocument(
            source_format=self.source_format,
            layout_text=layout_text,
            naive_text=naive_text,
            table_texts=table_texts,
            textbox_texts=textbox_texts,
            has_layout_geometry=False,
        )

    def _tables(self, document: DocxDocument) -> list[str]:
        cells = []
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    text = cell.text.strip()
                    if text:
                        cells.append(text)
        return cells

    def _textboxes(self, document: DocxDocument) -> list[str]:
        body = document.element.body
        texts = []
        for content in body.iter(qn("w:txbxContent")):
            text = "\n".join(
                node.text for node in content.iter(qn("w:t")) if node.text
            ).strip()
            if text:
                texts.append(text)
        return texts
