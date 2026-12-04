---
name: voiceover
description: Generate Vietnamese/multilingual voiceover via 9Router TTS and Whisper STT timestamps for scripts, TVCs, or HyperFrames. Clarifies model, voice, and STT mode by context.
argument-hint: "[--text <string> | --file <path> | --project <dir>]"
license: MIT
---

# Voiceover (Context-Aware 9Router TTS + STT)

Synthesize speech via **9Router** (`POST /v1/audio/speech`) and optional word-level timestamps via **Whisper STT** (`POST /v1/audio/transcriptions`), producing `.wav` audio and `audio_meta.json` for HyperFrames, Remotion, and video pipelines.

Both `--model` (TTS) and `--stt-model` / `--no-stt` (STT) are **required** on every run — there are no silent defaults.

## Workflow

### 1. Inspect context & budget
Before choosing or running anything, inspect the input (`--text`, `--file`, or `audio_request.json`):
- **Use case & quality bar**: Is this a final programmatic TVC / commercial hook (needs expressive, natural prosody) or a rough timing draft / long narration?
- **Character count & credit budget**: Count total characters across all lines and estimate ElevenLabs free-tier spend (`10,000 credits/month`: `0.5 credit/char` for Flash/Turbo v2.5 vs `1 credit/char` for Multilingual v2 / v3).
- **Live availability**: Query `$NINEROUTER_URL/v1/models/tts` (and `/v1/audio/voices?provider=...&lang=vi`) when you need to confirm which providers or voices are currently active.

**Done when:** You know the character count, use case, and available 9Router voices/models.

### 2. Clarify & recommend before running
Unless the user or `audio_request.json` already specifies **both** the exact TTS `--model`/`--voice` and the STT mode (`--stt-model` or `--no-stt`), ask the user before executing:
- Present **2–3 concrete options** matched to the context, stating the **reason** and estimated credit cost for each:
  - *Programmatic TVC / expressive lines*: recommend **ElevenLabs** (`el/eleven_flash_v2_5/<voice_id>` at 0.5 credit/char to stretch the 10k monthly quota, or `el/eleven_multilingual_v2/<voice_id>` at 1 credit/char for hero hooks).
  - *Rough timing draft / zero-cost test*: recommend **Edge TTS** (`edge-tts/vi-VN-HoaiMyNeural` or `vi-VN-NamMinhNeural`, free) so ElevenLabs credits are saved for final renders.
- Ask for the **STT / transcript mode**: recommend `groq/whisper-large-v3-turbo` (free, millisecond word timestamps for captions/Remotion) or `--no-stt` (audio + duration only). Use Whisper models for STT; keep ElevenLabs strictly for TTS.

**Done when:** The user has confirmed the exact TTS model/voice and STT mode.

### 3. Execute `voiceover.mjs`
Run with explicit flags (`--model` and either `--stt-model` or `--no-stt`):

```bash
# Example: ElevenLabs Flash v2.5 TTS + Groq Whisper word timestamps
node ~/.agents/skills/voiceover/scripts/voiceover.mjs \
  --project path/to/project \
  --model el/eleven_flash_v2_5/<voice_id> \
  --stt-model groq/whisper-large-v3-turbo

# Example: Standalone text, audio only
node ~/.agents/skills/voiceover/scripts/voiceover.mjs \
  --text "Xin chào các bạn." \
  --model edge-tts/vi-VN-HoaiMyNeural \
  --no-stt \
  --out speech.wav
```

Run `node ~/.agents/skills/voiceover/scripts/voiceover.mjs --help` for the full CLI flag reference and `.env` search order (`NINEROUTER_URL`, `NINEROUTER_KEY`, `GROQ_API_KEY`).

**Done when:** The command exits `0`.

### 4. Verify output
- Confirm every requested `.wav` file exists and `audio_meta.json` has valid `duration_s`.
- When captions or word-sync are required, verify `words.length > 0` for every line.
- For line-level fixes, re-run only the affected IDs with `--only <ids> --force`.

---

See [references/options.md](references/options.md) for 9Router provider `model` formats, ElevenLabs credit tiers, STT fallback behaviour, and `audio_request.json` / `audio_meta.json` schemas.
