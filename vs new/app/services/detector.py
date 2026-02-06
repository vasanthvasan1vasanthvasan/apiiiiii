from __future__ import annotations

import io
from functools import lru_cache

import soundfile as sf
import torch
import torchaudio
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForSequenceClassification

from app.models.result import DetectionResult

MODEL_ID = "garystafford/wav2vec2-deepfake-voice-detector"
TARGET_SAMPLE_RATE = 16000


@lru_cache(maxsize=1)
def _load_model() -> tuple[Wav2Vec2ForSequenceClassification, Wav2Vec2FeatureExtractor, torch.device]:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_ID)
    model = Wav2Vec2ForSequenceClassification.from_pretrained(MODEL_ID)
    model.to(device)
    model.eval()
    return model, feature_extractor, device


def _decode_audio_with_soundfile(audio_bytes: bytes) -> tuple[torch.Tensor, int]:
    try:
        data, sample_rate = sf.read(io.BytesIO(audio_bytes), dtype="float32", always_2d=True)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            "Could not decode audio. MP3 needs FFmpeg/torchcodec; WAV/FLAC are recommended."
        ) from exc

    waveform = torch.from_numpy(data.T)  # shape: (channels, samples)
    return waveform, sample_rate


def _decode_audio(audio_bytes: bytes) -> torch.Tensor:
    try:
        waveform, sample_rate = torchaudio.load(io.BytesIO(audio_bytes))
    except Exception:  # noqa: BLE001
        waveform, sample_rate = _decode_audio_with_soundfile(audio_bytes)

    if waveform.ndim > 1 and waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)

    if sample_rate != TARGET_SAMPLE_RATE:
        waveform = torchaudio.functional.resample(
            waveform, orig_freq=sample_rate, new_freq=TARGET_SAMPLE_RATE
        )

    return waveform.squeeze(0)


def _map_label_to_prediction(label: str, label_id: int) -> str:
    normalized = label.lower()
    if any(token in normalized for token in ["fake", "spoof", "ai"]):
        return "AI-generated"
    if any(token in normalized for token in ["real", "human", "bonafide", "genuine"]):
        return "Human"
    return "AI-generated" if label_id == 1 else "Human"


def detect_voice(audio_bytes: bytes) -> DetectionResult:
    """
    Deepfake detection using a real Wav2Vec2 model.
    Falls back to CPU if CUDA is not available.
    """
    model, feature_extractor, device = _load_model()
    waveform = _decode_audio(audio_bytes)

    inputs = feature_extractor(
        waveform.numpy(), sampling_rate=TARGET_SAMPLE_RATE, return_tensors="pt"
    )

    with torch.no_grad():
        logits = model(input_values=inputs.input_values.to(device)).logits
        probs = torch.softmax(logits, dim=-1).squeeze(0)

    label_id = int(torch.argmax(probs).item())
    confidence = float(probs[label_id].item())
    label = model.config.id2label.get(label_id, f"LABEL_{label_id}")
    prediction = _map_label_to_prediction(label, label_id)

    return DetectionResult(prediction=prediction, confidence=round(confidence, 4))
