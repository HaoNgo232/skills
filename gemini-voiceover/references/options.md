# Models, voices and failure behaviour

## Models

| Model | Notes |
| --- | --- |
| `gemini-3.8-flash-tts` | default; WAV out; structured style annotation |
| `gemini-3.8-flash-lite-tts` | cheaper, faster |
| `gemini-3.1-flash-tts-preview` | PCM out, wrapped as WAV |
| `gemini-2.5-pro-preview-tts` | PCM out; highest quality of the 2.5 line |
| `gemini-2.5-flash-preview-tts` | PCM out; preview model |

Exact Developer API ids — Cloud TTS aliases such as `gemini-2.5-flash-tts` are rejected. On pre-3.8 models the style is sent as a prompt prefix before the text, so keep it a direction, not a sentence to read.

`speed` is unsupported; the engine and this script reject anything but `1`. Pace with `style`.

The free tier allows about 10 TTS requests per model per day. A 429 that names a reset hours away is that quota, not a transient blip — switch model or key, or wait it out.

## Voices

Prebuilt: `Kore` (default), `Achird`, `Aoede`, `Puck`, `Charon`, `Fenrir`.
Vietnamese has no dedicated voice — all prebuilt voices are multilingual, so pick one and listen on a real line before batching.

## Flags

The script's `--help` is authoritative. One knob lives outside it: `TTS_CONCURRENCY` (default `2`) caps parallel lines — raise it only on a paid key.

## Failure behaviour

- Gemini and Groq 429/5xx are retried four times with backoff, honouring `Retry-After` up to 60 s. Beyond that the run stops instead of sleeping: a free-tier daily quota takes hours to reset, so retrying cannot succeed.
- A line that still fails is omitted and reported; the run writes what succeeded and exits `1`.
- Exit `0` means every requested line produced a wav with at least one word. A line with zero words is still written — check `words.length` when captions matter.
- Transcript mistakes are narration mistakes: fix the text in the request and re-run that line with `--only <id> --force`, rather than editing timings.
