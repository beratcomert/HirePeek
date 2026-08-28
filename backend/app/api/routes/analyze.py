from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from app.config import MAX_UPLOAD_BYTES
from app.core.errors import DocumentParseError, FileTooLargeError
from app.domain.models import AnalysisResponse
from app.extractors import get_extractor
from app.scoring.engine import ScoringEngine

router = APIRouter()
engine = ScoringEngine()


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(file: UploadFile = File(...)) -> AnalysisResponse:
    extractor = get_extractor(file.filename or "")

    payload = await file.read()
    if not payload:
        raise DocumentParseError("Dosya boş.")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise FileTooLargeError(
            f"Dosya çok büyük. Üst sınır: {MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
        )

    return engine.analyze(extractor.extract(payload))
