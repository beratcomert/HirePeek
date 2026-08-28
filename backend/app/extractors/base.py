from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.document import ParsedDocument


class Extractor(ABC):
    """Bir dosya formatını ParsedDocument'e çeviren birim."""

    source_format: str
    extensions: tuple[str, ...]
    content_types: tuple[str, ...]

    @abstractmethod
    def extract(self, data: bytes) -> ParsedDocument: ...
