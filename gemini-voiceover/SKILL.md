---
name: gemini-voiceover
description: >
  Generate Vietnamese or multilingual voiceover using Google Gemini TTS with Groq Whisper
  word-level timestamps. Can run standalone in any directory (direct text or file input)
  or in HyperFrames projects (<project>/audio_request.json -> audio_meta.json).
  Supports per-line delivery style, line regeneration (--only), and global/local .env setup.
argument-hint: "[--text <string> | --file <path> | --project <dir>]"
license: MIT
---

# Gemini Voiceover (Standalone & Project Mode)

Synthesize speech using Google Gemini TTS and generate millisecond-accurate word-level timestamps using Groq Whisper. Outputs `.wav` audio and `audio_meta.json` compatible with HyperFrames, Remotion, and video/caption pipelines.

---

## 1. Environment & Setup (Global or Local)

The tool requires `ffmpeg` and `ffprobe` on `PATH`, and two API keys:
- `GEMINI_API_KEY` (or `GOOGLE_API_KEY`)
- `GROQ_API_KEY`

### Global Setup (Recommended - run anywhere without per-project setup)
Place your keys once in `~/.agents/.env` or `~/.gemini-voiceover/.env`:

```env
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
GEMINI_TTS_VOICE=Achird
GROQ_STT_MODEL=whisper-large-v3-turbo
```

The script automatically searches for environment variables in:
1. Active OS environment variables (`process.env`)
2. `--env <path>` (explicit path)
3. `.env` in current or parent directories (up to 6 levels)
4. Local skill directory `.env`
5. Global user directories (`~/.agents/.env`, `~/.gemini-voiceover/.env`, `~/.env`)

---

## 2. Usage Modes

### Mode A: Standalone Direct Text (Quick TTS anywhere)
Synthesize speech directly from a text string or multi-line string:

```bash
# Single line directly to a wav file:
node ~/.agents/skills/gemini-voiceover/scripts/tts-gemini-groq.mjs --text "Xin chào các bạn, đây là giọng đọc từ Google Gemini." --out speech.wav

# With custom voice and style:
node ~/.agents/skills/gemini-voiceover/scripts/tts-gemini-groq.mjs --text "Đoạn văn này cần đọc thật truyền cảm." --voice Achird --style "Giọng nam miền Nam, ấm áp, nhịp điệu chậm rãi" --out voice.wav
```

### Mode B: Standalone Script File (Text or JSON)
Read a `.txt` file (one sentence per line) or a structured `.json` file:

```bash
# Plain text file (generates 01.wav, 02.wav, ... in ./voices):
node ~/.agents/skills/gemini-voiceover/scripts/tts-gemini-groq.mjs --file script.txt --voice-dir ./voices

# Structured JSON file:
node ~/.agents/skills/gemini-voiceover/scripts/tts-gemini-groq.mjs --file script.json --out ./output/audio_meta.json
```

### Mode C: HyperFrames / Studio Project Mode
When working inside a video project with `audio_request.json`:

```bash
node ~/.agents/skills/gemini-voiceover/scripts/tts-gemini-groq.mjs --project path/to/project
```

`audio_request.json` example:
```json
{
  "provider": "gemini",
  "lang": "vi",
  "voice": "Achird",
  "tts_model": "gemini-3.8-flash-tts",
  "style": "Giọng nam miền Nam, ấm, rõ ràng, tốc độ vừa phải.",
  "lines": [
    { "id": "01", "text": "Xử lý đất đầu vụ giúp cây mạ bén rễ nhanh." },
    { "id": "02", "text": "Bà con cần dọn sạch bờ cỏ trước khi xạ.", "style": "Chậm hơn một chút." }
  ]
}
```

---

## 3. Options & Flags

| Flag | Description | Default |
| --- | --- | --- |
| `--text <string>` | Direct text to speak (splits on newlines) | `null` |
| `--file <path>` | Input text or JSON file | `null` |
| `--project <dir>` | Project root containing `audio_request.json` | `.` |
| `--out <path>` | Output `.wav` or `audio_meta.json` destination | `<project>/audio_meta.json` |
| `--voice-dir <dir>` | Directory where `.wav` files are saved | `assets/voice` |
| `--voice <id>` | Voice name: `Kore`, `Achird`, `Aoede`, `Puck`, `Charon`, `Fenrir` | `Achird` / `Kore` |
| `--style <text>` | Delivery style prompt / annotation | (from request/flag) |
| `--lang <code>` | STT language code for Groq Whisper | `vi` |
| `--only <ids>` | Regenerate only specific IDs (e.g. `--only 01,03`) | all |
| `--force` | Force re-synthesizing even if `.wav` already exists | false |
| `--env <path>` | Explicit `.env` file path | auto-search |

---

## 4. Output Format

For project mode or multi-line files, `audio_meta.json` contains word-level timestamps:
```json
{
  "tts_provider": "gemini",
  "voice_id": "Achird",
  "voices": [
    {
      "id": "01",
      "path": "assets/voice/01.wav",
      "duration_s": 4.32,
      "words": [
        { "id": "w01-1", "text": "Xử", "start": 0.28, "end": 0.58 },
        { "id": "w01-2", "text": "lý", "start": 0.58, "end": 0.85 }
      ]
    }
  ],
  "total_duration_s": 4.32
}
```

Refer to [references/options.md](references/options.md) for full details on models, voices, and quota handling.
