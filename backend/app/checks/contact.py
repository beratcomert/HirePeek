from __future__ import annotations

import re

from app.checks.base import Check, CheckOutcome
from app.domain.document import ParsedDocument

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")
PHONE_RE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
LINK_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:linkedin\.com|github\.com|gitlab\.com)/[\w\-./]+",
    re.IGNORECASE,
)

MIN_PHONE_DIGITS = 10


def _phone(text: str) -> str | None:
    for match in PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if MIN_PHONE_DIGITS <= len(digits) <= 15:
            return match.group().strip()
    return None


class ContactInfoCheck(Check):
    name = "contact_info"
    dimension = "contact"
    weight = 2.0

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        text = doc.naive_text or doc.layout_text
        email_match = EMAIL_RE.search(text)
        email = email_match.group() if email_match else None
        phone = _phone(text)
        links = list(dict.fromkeys(LINK_RE.findall(text)))

        present = sum(bool(x) for x in (email, phone, links))
        score = 100 * present / 3

        issues = []
        if not email:
            issues.append(
                (
                    "critical",
                    "Metinde e-posta adresi bulunamadı. Adresin bir görsel/ikon içine "
                    "gömülüyse ATS iletişim bilgini hiç okuyamaz — düz metin olarak yaz.",
                )
            )
        if not phone:
            issues.append(
                (
                    "high",
                    "Metinde telefon numarası bulunamadı. Numarayı düz metin olarak, "
                    "ülke kodu ile birlikte ekle.",
                )
            )
        if not links:
            issues.append(
                (
                    "low",
                    "LinkedIn / GitHub bağlantısı bulunamadı. Bağlantıyı tam URL olarak "
                    "yazmak (yalnızca ikon değil) ATS'in yakalamasını sağlar.",
                )
            )

        return CheckOutcome(
            score=score,
            issues=issues,
            detected={"email": email, "phone": phone, "links": links},
        )


class ContactPlacementCheck(Check):
    """İletişim bilgisi yalnızca sayfa header/footer'ında ise risklidir."""

    name = "contact_placement"
    dimension = "contact"

    def run(self, doc: ParsedDocument) -> CheckOutcome:
        if not doc.has_layout_geometry:
            return CheckOutcome(score=100)

        full = doc.layout_text
        body = doc.body_text
        stranded = []

        if EMAIL_RE.search(full) and not EMAIL_RE.search(body):
            stranded.append("e-posta adresin")
        if _phone(full) and not _phone(body):
            stranded.append("telefon numaran")

        if not stranded:
            return CheckOutcome(score=100)

        return CheckOutcome(
            score=40,
            issues=[
                (
                    "medium",
                    f"{' ve '.join(stranded).capitalize()} yalnızca sayfa "
                    "header/footer alanında görünüyor. Bazı ATS'ler bu alanları tamamen "
                    "atar — bilgiyi sayfa gövdesine taşı.",
                )
            ],
        )
