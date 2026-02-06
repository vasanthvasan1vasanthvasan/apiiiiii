from dataclasses import dataclass


@dataclass(frozen=True)
class DetectionResult:
    prediction: str
    confidence: float
