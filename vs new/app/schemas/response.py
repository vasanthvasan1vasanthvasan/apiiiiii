from pydantic import BaseModel, Field


class DetectionResponse(BaseModel):
    prediction: str = Field(..., examples=["Human", "AI-generated"])
    confidence: float = Field(..., ge=0, le=1, examples=[0.93])
