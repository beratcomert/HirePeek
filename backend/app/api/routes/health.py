from __future__ import annotations

from fastapi import APIRouter

from app.config import APP_VERSION
from app.extractors import SUPPORTED_EXTENSIONS

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "version": APP_VERSION,
        "supported_formats": list(SUPPORTED_EXTENSIONS),
    }
