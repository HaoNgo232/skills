# 9Router TTS/STT Formats, Credit Tiers & Schemas

## Discovering available models & voices

Query the running 9Router instance (`$NINEROUTER_URL`, default `http://localhost:20128`):
```bash
curl http://localhost:20128/v1/models/tts
curl "http://localhost:20128/v1/audio/voices?provider=edge-tts&lang=vi"
curl http://localhost:20128/v1/models/stt
```

## TTS `model` formats & cost guidance (`POST /v1/audio/speech`)

| Provider | Example `model` | Cost / Notes |
| --- | --- | --- |
| `elevenlabs` | `el/eleven_flash_v2_5/<voice_id>` | **0.5 credit/char** (~20k chars / 10k free quota); fast, good for TVCs on budget |
| `elevenlabs` | `el/eleven_multilingual_v2/<voice_id>` | **1 credit/char** (~10k chars / 10k free quota); richer prosody for key hooks |
| `elevenlabs` | `el/<voice_id>` | Uses 9Router default (`eleven_flash_v2_5`) |
| `openai` | `openai/tts-1/alloy`, `openai/gpt-4o-mini-tts/nova` | Pay-as-you-go OpenAI |
| `edge-tts` | `edge-tts/vi-VN-HoaiMyNeural`, `edge-tts/vi-VN-NamMinhNeural` | **Free (0đ)**, robotic for TVCs — best for timing drafts |
| `google-tts` | `google-tts/vi` | **Free (0đ)**, basic |

Audio returned by 9Router (MP3/OGG/FLAC/M4A) is automatically converted to `.wav` via `ffmpeg` (or written directly if already WAV).

## STT `model` formats (`POST /v1/audio/transcriptions`)

| Provider | Example `model` | Notes |
| --- | --- | --- |
| `groq` | `groq/whisper-large-v3-turbo`, `groq/whisper-large-v3` | Free tier, millisecond `words[]` timestamps; auto-falls back to direct `GROQ_API_KEY` if 9Router lacks Groq credentials |
| `openai` | `openai/whisper-1` | OpenAI Whisper |
| `deepgram` | `deepgram/nova-3` | Deepgram Nova |

> **ElevenLabs is for TTS only:** `voiceover.mjs` blocks `el/*` and `elevenlabs/*` on `--stt-model` to preserve TTS credits. Pass `--no-stt` when word timestamps are not needed.

## Project schemas

`audio_request.json` input:
```json
{
  "lang": "vi",
  "tts_model": "el/eleven_flash_v2_5/<voice_id>",
  "stt_model": "groq/whisper-large-v3-turbo",
  "lines": [
    { "id": "01", "text": "Câu thoại thứ nhất." },
    { "id": "02", "text": "Câu thoại thứ hai.", "model": "el/eleven_multilingual_v2/<voice_id>" }
  ]
}
```

`audio_meta.json` output:
```json
{
  "tts_provider": "9router",
  "tts_model": "el/eleven_flash_v2_5/<voice_id>",
  "stt_model": "groq/whisper-large-v3-turbo",
  "voice_id": "el/eleven_flash_v2_5/<voice_id>",
  "voices": [
    {
      "id": "01",
      "path": "assets/voice/01.wav",
      "duration_s": 4.32,
      "words": [
        { "id": "w01-1", "text": "Câu", "start": 0.28, "end": 0.58 }
      ]
    }
  ],
  "total_duration_s": 4.32
}
```

## Failure behaviour

- `TTS_CONCURRENCY` (default `2`) caps parallel lines.
- 9Router/Groq `429` and `5xx` responses are retried up to 4 times with exponential backoff, honouring `Retry-After` up to 60 s.
- A line that still fails is omitted and reported; the run writes what succeeded and exits `1`.
