import os

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def setup_module() -> None:
    os.environ["API_TOKEN"] = "test-token"
    get_settings.cache_clear()


def test_detect_success() -> None:
    client = TestClient(app)
    response = client.post(
        "/v1/detect",
        headers={"Authorization": "Bearer test-token"},
        files={"file": ("sample.wav", b"audio-data")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert "prediction" in payload
    assert "confidence" in payload


def test_detect_missing_token() -> None:
    client = TestClient(app)
    response = client.post(
        "/v1/detect",
        files={"file": ("sample.wav", b"audio-data")},
    )
    assert response.status_code == 401
