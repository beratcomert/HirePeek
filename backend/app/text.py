from __future__ import annotations

# "İ".lower() Python'da birleşik aksan (i + U+0307) üretir ve "iş" ile eşleşmez.
# Bu yüzden karşılaştırmadan önce Türkçe harfleri ASCII'ye katlıyoruz.
_TR_FOLD = str.maketrans(
    {
        "İ": "i",
        "I": "i",
        "ı": "i",
        "Ğ": "g",
        "ğ": "g",
        "Ü": "u",
        "ü": "u",
        "Ş": "s",
        "ş": "s",
        "Ö": "o",
        "ö": "o",
        "Ç": "c",
        "ç": "c",
        "Â": "a",
        "â": "a",
    }
)


def fold(text: str) -> str:
    """Dil-bağımsız karşılaştırma için metni sadeleştirir."""
    return text.translate(_TR_FOLD).lower()
