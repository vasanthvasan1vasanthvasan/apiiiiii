from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status

from app.core.security import require_token
from app.schemas.request import Base64DetectionRequest, UrlDetectionRequest
from app.schemas.response import DetectionResponse
from app.services.audio import read_and_validate_audio, read_and_validate_base64
from app.services.detector import detect_voice
from app.services.fetcher import fetch_audio_from_url

router = APIRouter(prefix="/v1", tags=["detect"])


@router.post("/detect", response_model=DetectionResponse)
async def detect_endpoint(
    _: None = Depends(require_token),
    file: UploadFile = File(...),
) -> DetectionResponse:
    audio_bytes = await read_and_validate_audio(file)
    try:
        result = detect_voice(audio_bytes)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    return DetectionResponse(prediction=result.prediction, confidence=result.confidence)


@router.post("/detect-url", response_model=DetectionResponse)
async def detect_url_endpoint(
    payload: UrlDetectionRequest,
    _: None = Depends(require_token),
) -> DetectionResponse:
    audio_bytes = await fetch_audio_from_url(str(payload.url))
    try:
        result = detect_voice(audio_bytes)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    return DetectionResponse(prediction=result.prediction, confidence=result.confidence)


@router.post("/detect-base64", response_model=DetectionResponse)
async def detect_base64_endpoint(
    payload: Base64DetectionRequest,
    _: None = Depends(require_token),
) -> DetectionResponse:
    audio_bytes = read_and_validate_base64(payload.audio_base64, payload.audio_format)
    try:
        result = detect_voice(audio_bytes)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    return DetectionResponse(prediction=result.prediction, confidence=result.confidence)
