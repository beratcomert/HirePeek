from __future__ import annotations

from dataclasses import dataclass, field

HEADER_BAND = 0.10
FOOTER_BAND = 0.90


@dataclass(frozen=True)
class TextBlock:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float


@dataclass
class Page:
    number: int
    width: float
    height: float
    blocks: list[TextBlock] = field(default_factory=list)

    def in_header(self, block: TextBlock) -> bool:
        return self.height > 0 and block.y1 <= self.height * HEADER_BAND

    def in_footer(self, block: TextBlock) -> bool:
        return self.height > 0 and block.y0 >= self.height * FOOTER_BAND

    @property
    def body_text(self) -> str:
        return "\n".join(
            b.text for b in self.blocks if not self.in_header(b) and not self.in_footer(b)
        )


@dataclass
class ParsedDocument:
    """Tüm extractor'ların ürettiği, tüm check'lerin tükettiği ortak ara temsil.

    Yeni bir dosya formatı desteklemek bunu doldurmaktan ibarettir; check'ler
    formatı hiç bilmez.
    """

    source_format: str
    layout_text: str
    naive_text: str
    pages: list[Page] = field(default_factory=list)
    table_texts: list[str] = field(default_factory=list)
    textbox_texts: list[str] = field(default_factory=list)
    has_layout_geometry: bool = False

    @property
    def page_count(self) -> int:
        return max(len(self.pages), 1)

    @property
    def body_text(self) -> str:
        if not self.has_layout_geometry:
            return self.layout_text
        return "\n".join(p.body_text for p in self.pages)
