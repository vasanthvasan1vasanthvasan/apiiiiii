from pydantic import BaseModel, HttpUrl, Field


class UrlDetectionRequest(BaseModel):
    url: HttpUrl = Field(..., description="Publicly accessible audio file URL")


class Base64DetectionRequest(BaseModel):
    language: str = Field(..., description="Language of the audio, e.g., en")
    audio_format: str = Field(..., description="Audio format, e.g., wav, mp3")
    audio_base64: str = Field(..., description="Base64-encoded audio content")
