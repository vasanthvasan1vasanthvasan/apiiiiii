# API Guide

## POST /v1/detect

Headers:
- `Authorization: Bearer <API_TOKEN>`

Form data:
- `file` (audio file: wav, mp3, mp4, flac, m4a, ogg, aac)

Example response:

```json
{
  "prediction": "AI-generated",
  "confidence": 0.93
}
```

## POST /v1/detect-url

Headers:
- `Authorization: Bearer <API_TOKEN>`

JSON body:

```json
{
  "url": "https://example.com/sample.wav"
}
```

## POST /v1/detect-base64

Headers:
- `x-api-key: <API_TOKEN>`

JSON body:

```json
{
  "language": "en",
  "audio_format": "wav",
  "audio_base64": "<base64>"
}
```
