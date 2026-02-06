from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routes.detect import router as detect_router
from app.utils.logging import configure_logging

configure_logging()

app = FastAPI(
    title="AI-Generated Voice Detection API",
    version="0.2.0",
    description="Detects whether an audio sample is human or AI-generated.",
)

app.include_router(detect_router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def ui() -> FileResponse:
    return FileResponse("app/static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
