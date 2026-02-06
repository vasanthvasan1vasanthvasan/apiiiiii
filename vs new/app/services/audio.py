from __future__ import annotations

import base64
import shutil
import subprocess

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings


def _resolve_ffmpeg() -> str | None:
    settings = get_settings()
    if settings.ffmpeg_path:
        return settings.ffmpeg_path
    return shutil.which("ffmpeg")


def _convert_to_wav_with_ffmpeg(data: bytes) -> bytes:
    ffmpeg_bin = _resolve_ffmpeg()
    if not ffmpeg_bin:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                "MP3/MP4/M4A decoding requires FFmpeg. "
                "Install FFmpeg (full-shared build) and ensure ffmpeg is in PATH, "
                "or set FFMPEG_PATH, or upload WAV/FLAC instead."
            ),
        )

    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-i", "pipe:0", "-f", "wav", "-ac", "1", "-ar", "16000", "pipe:1"],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Could not decode audio via FFmpeg. Please try WAV/FLAC.",
        ) from exc

    return proc.stdout


async def read_and_validate_audio(file: UploadFile) -> bytes:
    settings = get_settings()

    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing filename")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: .{ext}",
        )

    data = await file.read()
    max_bytes = settings.max_file_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.max_file_mb} MB limit",
        )

    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")

    if ext in {"mp3", "mp4", "m4a", "aac"}:
        return _convert_to_wav_with_ffmpeg(data)

    return data


def read_and_validate_base64(audio_base64: str, audio_format: str) -> bytes:
    settings = get_settings()
    ext = audio_format.lower().lstrip(".")

    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported audio format: .{ext}",
        )

    try:
        raw = base64.b64decode(audio_base64, validate=True)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid base64 audio payload",
        ) from exc

    if not raw:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty audio payload")

    if ext in {"mp3", "mp4", "m4a", "aac"}:
        return _convert_to_wav_with_ffmpeg(raw)

    return raw
