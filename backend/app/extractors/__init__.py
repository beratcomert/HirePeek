from __future__ import annotations

import os

from app.core.errors import UnsupportedFormatError
from app.extractors.base import Extractor
from app.extractors.docx import DocxExtractor
from app.extractors.pdf import PdfExtractor

# Yeni format desteği: Extractor'ı yaz, buraya ekle.
EXTRACTORS: tuple[Extractor, ...] = (PdfExtractor(), DocxExtractor())

SUPPORTED_EXTENSIONS: tuple[str, ...] = tuple(
    ext for e in EXTRACTORS for ext in e.extensions
)


def get_extractor(filename: str) -> Extractor:
    ext = os.path.splitext(filename)[1].lower()
    for extractor in EXTRACTORS:
        if ext in extractor.extensions:
            return extractor
    raise UnsupportedFormatError(
        f"Desteklenmeyen dosya formatı: '{ext or filename}'. "
        f"Desteklenenler: {', '.join(SUPPORTED_EXTENSIONS)}"
    )


__all__ = ["Extractor", "get_extractor", "EXTRACTORS", "SUPPORTED_EXTENSIONS"]
