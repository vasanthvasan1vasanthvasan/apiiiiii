from __future__ import annotations

import os
from functools import lru_cache


class Settings:
    def __init__(self) -> None:
        self.api_token = os.getenv("API_TOKEN", "dev-token")
        self.max_file_mb = int(os.getenv("MAX_FILE_MB", "20"))
        self.allowed_extensions = {"wav", "mp3", "mp4", "flac", "m4a", "ogg", "aac"}
        self.ffmpeg_path = os.getenv("FFMPEG_PATH", "").strip()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
