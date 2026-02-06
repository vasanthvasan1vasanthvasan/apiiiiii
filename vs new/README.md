# AI-Generated Voice Detection API Platform

Backend service that classifies an audio sample as Human or AI-generated and returns a JSON response.

## Quickstart

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open the demo UI at `http://localhost:8000/`.

## GPU Setup Notes

This build uses a Wav2Vec2 deepfake detection model and will run on GPU if CUDA is available.
If you want GPU acceleration, install a CUDA-enabled PyTorch build that matches your driver.
Otherwise it will automatically fall back to CPU.

MP3/MP4/M4A/AAC uploads require FFmpeg (full-shared build) in your PATH. WAV/FLAC work without FFmpeg.
If PATH isn't updated, you can set `FFMPEG_PATH` to the full path of `ffmpeg.exe`.

## Configuration

Environment variables:
- `API_TOKEN` (default: `dev-token`)
- `MAX_FILE_MB` (default: `20`)

## Example Requests

Hackathon tester (base64 JSON):

```powershell
$token = \"dev-token\"
Invoke-RestMethod -Method Post `
  -Uri \"http://localhost:8000/v1/detect-base64\" `
  -Headers @{ \"x-api-key\" = $token } `
  -ContentType \"application/json\" `
  -Body '{\"language\":\"en\",\"audio_format\":\"wav\",\"audio_base64\":\"...\"}'
```

File upload:

```powershell
$token = "dev-token"
curl.exe -X POST "http://localhost:8000/v1/detect" `
  -H "Authorization: Bearer $token" `
  -F "file=@sample.wav"
```

URL upload:

```powershell
$token = "dev-token"
Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/v1/detect-url" `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"url":"https://example.com/sample.wav"}'
```

Response:

```json
{
  "prediction": "AI-generated",
  "confidence": 0.93
}
```

## Notes

This build uses a real Wav2Vec2 deepfake detection model. It will download the model
weights on first run, which can take a minute and requires an internet connection.
