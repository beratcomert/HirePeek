from __future__ import annotations

import os
from typing import Final

APP_NAME: Final = "HirePeek ATS Parseability API"
APP_VERSION: Final = "0.1.0"

MAX_UPLOAD_BYTES: Final = int(os.getenv("HIREPEEK_MAX_UPLOAD_BYTES", 10 * 1024 * 1024))

CORS_ORIGINS: Final = [
    o.strip()
    for o in os.getenv("HIREPEEK_CORS_ORIGINS", "http://localhost:3000").split(",")
    if o.strip()
]

# Ağırlıklar toplamı 1.0 olmalı. Yeni bir boyut eklerken buraya kaydet ve
# check'lerde aynı anahtarı `dimension` olarak kullan.
DIMENSION_WEIGHTS: Final[dict[str, float]] = {
    "extractability": 0.30,
    "layout": 0.20,
    "sections": 0.20,
    "contact": 0.15,
    "dates": 0.15,
}
