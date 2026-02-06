from __future__ import annotations

from urllib.parse import urlparse

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings


def _validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL must start with http or https",
        )


async def fetch_audio_from_url(url: str) -> bytes:
    _validate_url(url)
    settings = get_settings()
    max_bytes = settings.max_file_mb * 1024 * 1024

    async with httpx.AsyncClient(follow_redirects=True, timeout=10.0) as client:
        async with client.stream("GET", url) as response:
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to download audio (status {response.status_code})",
                )

            content_length = response.headers.get("content-length")
            if content_length and int(content_length) > max_bytes:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File exceeds {settings.max_file_mb} MB limit",
                )

            chunks: list[bytes] = []
            total = 0
            async for chunk in response.aiter_bytes():
                total += len(chunk)
                if total > max_bytes:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds {settings.max_file_mb} MB limit",
                    )
                chunks.append(chunk)

    return b"".join(chunks)
