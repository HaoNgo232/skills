# VieNeu-TTS Full API Reference Specification

Base URL: `http://localhost:8000` (or `http://127.0.0.1:8000`)  
Format: OpenAI-compatible REST API  
Auth: Optional Bearer token (configured via `VIENEU_API_KEY`). Unset by default on local deployments.

---

## 1. POST `/v1/audio/speech`

Synthesize Vietnamese text into speech. Streams audio chunk by chunk as it is generated.

### Request Body (JSON)

| Field | Type | Default | Valid Range / Options | Description |
|---|---|---|---|---|
| `input` | `string` | *(Required)* | 1 to 20,000 characters | Vietnamese text to synthesize. Chunked internally at `max_chars`. Supports emotion tags `[cười]`, `[thở dài]`, `[hắng giọng]`. |
| `voice` | `string` | `"Hải Đăng"` | Preset name or enrolled voice | Voice ID / name from `GET /v1/voices`. Case-sensitive. |
| `model` | `string` | `"vieneu-v3-turbo"` | Any string | Echoed back for OpenAI SDK compatibility. |
| `response_format`| `string` | `"wav"` | `"wav"`, `"pcm"` | `"wav"` has 44-byte streaming WAV header; `"pcm"` is raw 16-bit signed LE mono. |
| `stream_format` | `string` | `"audio"` | `"audio"`, `"sse"` | `"audio"` returns chunked binary stream; `"sse"` returns Server-Sent Events with base64 audio deltas. |
| `sample_rate` | `integer` | `48000` | `48000`, `24000`, `16000`, `8000` | Native model rate is 48kHz. Lower rates resampled on-the-fly via soxr with zero latency. |
| `temperature` | `float` | `0.8` | `0.0` to `2.0` | Sampling randomness. Lower is more monotone/stable; higher has more pitch variation. |
| `top_k` | `integer` | `25` | `1` to `1024` | Top-k acoustic tokens considered per generation step. |
| `top_p` | `float` | `0.95` | `0.0 < p <= 1.0` | Nucleus sampling probability threshold. |
| `repetition_penalty`| `float` | `1.2` | `1.0` to `2.0` | Penalizes repeating phoneme/acoustic tokens. |
| `max_chars` | `integer` | `256` | `64` to `512` | Maximum character length per internal generation slice. |
| `speed` | `float` | `1.0` | Any float | Accepted for OpenAI client compatibility (reported in header `X-VieNeu-Ignored`). |
| `instructions` | `string` | `null` | Any string | Accepted for compatibility (reported in header `X-VieNeu-Ignored`). |

### Response Headers
- `Content-Type`: `audio/wav`, `audio/pcm`, or `text/event-stream`.
- `X-Request-Id`: Unique request ID (e.g. `spk-59f209b6`).
- `X-Sample-Rate`: Target sample rate (e.g. `48000`).
- `X-VieNeu-Ignored`: Comma-separated list of accepted but unhandled fields (e.g. `speed`).
- `Cache-Control`: `no-store`.

### Server-Sent Events (`stream_format: "sse"`)
```
data: {"type": "speech.audio.delta", "audio": "<base64-encoded-audio-chunk>"}
...
data: {"type": "speech.audio.done", "usage": {"output_samples": 322560, "sample_rate": 48000, "seconds": 6.72}}
```

### HTTP Error Codes
- `400 Bad Request`: Invalid parameter, unknown voice name, unsupported format, or payload too large.
- `401 Unauthorized`: Invalid or missing Bearer token when `VIENEU_API_KEY` is configured.
- `429 Too Many Requests`: Server busy / queue full (header `Retry-After: 1` or `2`).
- `503 Service Unavailable`: Speech engine died or crashed (container must be restarted).

---

## 2. GET `/v1/voices`

Returns a list of all available voices (both built-in presets and runtime-enrolled clones).

### Response Body (JSON)
```json
{
  "object": "list",
  "data": [
    {
      "id": "Mai Anh",
      "name": "Mai Anh",
      "gender": "female",
      "featured": 4,
      "description": "Nữ · Bắc · Phong cách tin tức",
      "aliases": []
    }
  ]
}
```

---

## 3. POST `/v1/voices`

Enrolls a new voice in memory from a 3–8 second audio reference clip. Enrolled voices are immediately usable in `POST /v1/audio/speech`.

### Request Format: `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| `name` | `string` (Form) | Unique voice name (1–64 characters: letters, digits, spaces, `.`, `-`, `_`). Cannot overwrite built-in presets. |
| `file` | `binary` (File) | Audio reference clip (3–8s, max 20 MB). Supported extensions: `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`. |
| `denoise` | `boolean` (Form) | Optional (default: `true`). Applies noise reduction to reference audio before computing speaker embedding. |
| `description` | `string` (Form) | Optional text description of the voice. |

### HTTP Error Codes
- `400 Bad Request`: Malformed name or invalid audio clip.
- `409 Conflict`: Attempted to overwrite a built-in preset voice.
- `413 Payload Too Large`: Audio file exceeds 20 MB.

---

## 4. GET `/v1/models`

Lists available models for OpenAI SDK compatibility.

### Response Body (JSON)
```json
{
  "object": "list",
  "data": [
    {
      "id": "vieneu-v3-turbo",
      "object": "model",
      "created": 0,
      "owned_by": "vieneu",
      "sample_rate": 48000,
      "backend": "onnx",
      "max_streams": 1,
      "response_formats": ["pcm", "wav"],
      "stream_formats": ["audio", "sse"],
      "sample_rates": [48000, 24000, 16000, 8000]
    }
  ]
}
```

---

## 5. GET `/health`

Fast healthcheck endpoint for load balancers and container orchestrators.

### Response Body (JSON)
```json
{
  "status": "ok",
  "backend": "onnx",
  "max_streams": 1,
  "active": 0,
  "waiting": 0,
  "sample_rate": 48000
}
```
If the internal stream scheduler encounters an unrecoverable failure, returns HTTP `503` with `status: "error"`.
