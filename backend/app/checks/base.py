from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from app.domain.document import ParsedDocument


@dataclass
class CheckOutcome:
    score: float
    issues: list[tuple[str, str]] = field(default_factory=list)
    detected: dict[str, Any] = field(default_factory=dict)
    # Ölümcül bulgular (ör. taranmış PDF) diğer boyutların puanını anlamsız
    # kıldığı için genel puana tavan koyabilir.
    overall_cap: float | None = None


class Check(ABC):
    """Tek bir ATS sinyalini ölçen birim.

    Alt sınıf `app/checks/` altına konduğu anda registry tarafından otomatik
    keşfedilir; başka hiçbir yeri düzenlemek gerekmez.
    """

    name: str
    dimension: str
    weight: float = 1.0

    @abstractmethod
    def run(self, doc: ParsedDocument) -> CheckOutcome: ...
