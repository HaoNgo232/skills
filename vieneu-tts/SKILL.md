---
name: vieneu-tts
description: >
  Offline Vietnamese text-to-speech (TTS) and instant voice cloning using VieNeu-TTS v3 Turbo.
  Use when synthesizing Vietnamese speech, dubbing, generating audio with emotion tags (e.g. [cười], [thở dài], [hắng giọng]),
  cloning a voice from an audio reference clip, calling local OpenAI-compatible speech endpoints,
  or generating word-level timestamps and SRT subtitles for programmatic video (Remotion/HyperFrames).
argument-hint: "[--text <string>] [--voice <name>] [--out <path>] [--timestamps] [--srt]"
license: Apache-2.0
---

# VieNeu-TTS (On-Device Vietnamese Speech Synthesis & Voice Cloning)

On-device Vietnamese speech synthesis engine running via Docker with an OpenAI-compatible HTTP API (`http://localhost:8000/v1`). High fidelity, zero cloud dependencies, instant voice cloning from 3–8s audio clips, and emotion control.

- **Upstream Repository:** [https://github.com/pnnbao97/VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS)
- **Local Service URL:** `http://localhost:8000/v1`

### Disclosed References
To optimize context load, detailed references are split into dedicated companion files:
- **[Voice Catalog & Selection Matrix](references/voice-catalog.md):** Directory of 25 built-in voices categorized by Region (Northern, Central, Southern), Gender (Male, Female), and Speaking Style (News broadcast, Storytelling/Audiobook, Natural conversation).
- **[Full API Reference Specification](references/api-reference.md):** Complete specification of advanced API parameters (`stream_format: "sse"`, `temperature`, `top_k`, `top_p`, `repetition_penalty`, HTTP error codes, and response headers).
- **Dynamic Voice Discovery:** `python ~/.agents/skills/vieneu-tts/scripts/manage.py voices`

---

## 1. System Doctor & Initial Setup (Self-Healing)

To avoid token waste, agents do **not** run hardware benchmarks on routine calls. Use `doctor.py` only during initial setup or when troubleshooting an offline service:

```bash
# Diagnostic check (Docker status, hardware, container state, API health)
python ~/.agents/skills/vieneu-tts/scripts/doctor.py

# Auto-setup on a fresh machine (clones repo, detects CPU/GPU, configures .env, builds and starts container)
python ~/.agents/skills/vieneu-tts/scripts/doctor.py --setup
```

---

## 2. Service Lifecycle Management

VieNeu-TTS runs inside the Docker container `vieneu-tts-api-cpu`. Manage its lifecycle using either the provided Python script or standard Docker commands:

### Using Helper CLI
```bash
# Check status
python ~/.agents/skills/vieneu-tts/scripts/manage.py status

# Start service (if stopped)
python ~/.agents/skills/vieneu-tts/scripts/manage.py start

# Stop service (releases ~1.5 GB host RAM when idle)
python ~/.agents/skills/vieneu-tts/scripts/manage.py stop

# List all available voices
python ~/.agents/skills/vieneu-tts/scripts/manage.py voices
```

### Using Native Docker Commands
```bash
# Start container
docker start vieneu-tts-api-cpu

# Stop container
docker stop vieneu-tts-api-cpu

# Inspect health status
docker inspect -f '{{.State.Health.Status}}' vieneu-tts-api-cpu
```

> [!NOTE]
> When the service is first started after host reboot, loading the ONNX graphs and warming up takes ~10–15 seconds. Once initialized, the healthcheck responds with `200 OK`.

---

## 3. Audio Synthesis (TTS - Fast Path)

### Method A: Using Skill CLI (Recommended)
Zero-dependency Python CLI tool:

```bash
# Basic synthesis (default voice: Mai Anh, 48kHz WAV)
python ~/.agents/skills/vieneu-tts/scripts/tts.py --text "Xin chào! Đây là giọng đọc tiếng Việt chạy offline." --out output.wav

# Synthesis with specific voice and emotion tag
python ~/.agents/skills/vieneu-tts/scripts/tts.py \
  --text "Chào bạn! [cười] Rất vui được gặp lại bạn trong dự án này." \
  --voice "Hải Đăng" \
  --out speech_haidang.wav

# Custom sample rate (e.g. 24kHz for telephony or lightweight usage)
python ~/.agents/skills/vieneu-tts/scripts/tts.py --text "Kiểm tra âm thanh." --sample-rate 24000 --out sample_24k.wav

# Programmatic Video: Generate audio + word-level timestamps & SRT subtitles (Requires GROQ_API_KEY)
python ~/.agents/skills/vieneu-tts/scripts/tts.py \
  --text "Chào mừng các bạn đến với video tự động hóa thông minh." \
  --voice "Hao" \
  --timestamps \
  --srt \
  --out video_speech.wav
# Generates: video_speech.wav, video_speech.meta.json (word-by-word timing), and video_speech.srt
```

### Method B: Standard OpenAI API Endpoint (`POST /v1/audio/speech`)
Drop-in replacement for OpenAI TTS SDK or `curl`:

```bash
curl -X POST http://localhost:8000/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vieneu-v3-turbo",
    "input": "Hôm nay thời tiết thật đẹp, [cười] chúng ta cùng bắt đầu làm việc nhé!",
    "voice": "Mai Anh",
    "response_format": "wav"
  }' \
  --output speech.wav
```

#### Supported Emotion & Style Tags
VieNeu-TTS v3 Turbo natively supports **exactly 3 emotion/non-verbal tags** embedded into special phoneme tokens:
- `[cười]` (or `[chuckle]`): Inserts laughter / cheerful tone.
- `[thở dài]` (or `[sigh]`): Inserts a sigh / weary tone.
- `[hắng giọng]` (or `[clear throat]`): Inserts throat clearing.

> [!WARNING]
> Unrecognized tags (such as `[thì thầm]` or `[ngập ngừng]`) are not supported tokens and will be read out loud as literal text.

Speaking styles are tied to preset voice identities (`style_labels`):
- `tu_nhien`: Natural everyday speech (e.g. Hải Đăng, Mai Anh).
- `tin_tuc`: Formal broadcast / news anchor style (e.g. Thùy Dung, Minh Đức).
- `doc_truyen`: Expressive storytelling / audiobook narration (e.g. Mỹ Duyên, Quỳnh Anh).

---

## 4. Voice Cloning (Instant 3–8s Reference)

Enroll a reference audio clip (3–8 seconds) under a custom voice name. Once enrolled, the voice is immediately usable in `/v1/audio/speech`.

### Using Skill CLI
```bash
python ~/.agents/skills/vieneu-tts/scripts/clone_voice.py \
  --name "MyCustomVoice" \
  --file "/path/to/reference_clip.wav" \
  --description "Voice clone demo from short reference clip"
```

### Using HTTP API (`POST /v1/voices`)
```bash
curl -X POST http://localhost:8000/v1/voices \
  -F "name=MyCustomVoice" \
  -F "file=@/path/to/reference_clip.wav" \
  -F "denoise=true" \
  -F "description=Voice clone demo"
```

---

## 5. Programmatic Video & Word-Level Timestamps (Optional)

VieNeu-TTS itself is 100% offline and requires zero cloud keys. For programmatic video editors (Remotion, HyperFrames, CapCut) that require word-by-word kinetic subtitles or cut alignment:

- **Enabled automatically** when `GROQ_API_KEY` is present in `~/.agents/.env` or OS environment.
- **Checked via Doctor:** Run `python scripts/doctor.py` to see whether Groq alignment is `[OPTIONAL: ENABLED]` or `[OPTIONAL: DISABLED]`.

### Output Artifacts
Adding `--timestamps` and `--srt` generates synchronized files alongside the `.wav`:
1. `<name>.wav`: 48kHz audio speech.
2. `<name>.meta.json`: Word-level timestamps compatible with Remotion & HyperFrames:
   ```json
   {
     "duration": 3.44,
     "words": [
       {"word": "Chào", "start": 0.02, "end": 0.26},
       {"word": "mừng", "start": 0.26, "end": 0.48}
     ]
   }
   ```
3. `<name>.srt`: Standard subtitle file with segment start/end times.

---

## 6. Hardware Constraints & Tuning (Local Machine)

- **CPU Architecture:** Intel Core i7-10750H (Comet Lake, AVX2).
- **Precision:** Strictly **`fp32`** (`VIENEU_PRECISION=fp32`).
  - *Critical:* This CPU lacks VNNI (AVX512_VNNI / AVX_VNNI). Using `int8` precision will saturate the acoustic decoder and produce distorted or garbled speech.
- **Concurrency Gate:** `VIENEU_MAX_STREAMS=1`.
  - On CPU, streams run sequentially to maintain Real-Time Factor (RTF ~1.5–1.8, TTFA ~560ms).
  - Queue depth: 4 requests (`VIENEU_QUEUE=4`). Excess requests return `429 Retry-After`.
- **Memory Footprint:** ~1.5 GB RAM inside container.
  - When finished with bulk TTS tasks, run `manage.py stop` or `docker stop vieneu-tts-api-cpu` to reclaim RAM for the host.
