#!/usr/bin/env python3
"""
Optional Word-Level Audio Alignment using Groq Whisper.
Extracts millisecond-accurate timestamps and SRT subtitles for programmatic video (Remotion, HyperFrames).
Zero third-party dependencies (standard library urllib only).
"""
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from typing import Optional

DEFAULT_MODEL = os.environ.get("GROQ_STT_MODEL", "whisper-large-v3-turbo")


def find_groq_key() -> Optional[str]:
    """Search for GROQ_API_KEY in environment variables and global .env files."""
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key.strip()

    search_paths = [
        os.path.expanduser("~/.agents/.env"),
        os.path.expanduser("~/.env"),
        os.path.join(os.getcwd(), ".env"),
    ]

    for p in search_paths:
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("GROQ_API_KEY="):
                            val = line.split("=", 1)[1].strip().strip('"').strip("'")
                            if val:
                                return val
            except Exception:
                pass

    return None


def extract_word_timestamps(
    audio_path: str,
    groq_key: Optional[str] = None,
    language: str = "vi",
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Send audio to Groq Whisper and retrieve word-level timestamps.
    Returns: {"duration": float, "text": str, "words": list[dict], "segments": list[dict]}
    """
    api_key = groq_key or find_groq_key()
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not configured.\n"
            "To enable word-level timestamps, set GROQ_API_KEY in ~/.agents/.env or pass it as an environment variable."
        )

    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found at: {audio_path}")

    with open(audio_path, "rb") as f:
        audio_bytes = f.read()

    boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
    filename = os.path.basename(audio_path)

    body = bytearray()

    def add_field(name: str, value: str):
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode("utf-8"))

    add_field("model", model)
    add_field("response_format", "verbose_json")
    add_field("timestamp_granularities[]", "word")
    add_field("timestamp_granularities[]", "segment")
    add_field("language", language)

    # File field
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: audio/wav\r\n\r\n".encode("utf-8")
    )
    body.extend(audio_bytes)
    body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        data=bytes(body),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "VieNeu-TTS-Aligner",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode("utf-8"))


def format_srt_time(seconds: float) -> str:
    """Format seconds into HH:MM:SS,mmm"""
    millis = int(round((seconds % 1) * 1000))
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def save_srt(data: dict, output_srt: str) -> None:
    """Save segment timestamps as standard .srt subtitle file."""
    segments = data.get("segments", [])
    with open(output_srt, "w", encoding="utf-8") as f:
        for idx, seg in enumerate(segments, start=1):
            start = format_srt_time(seg.get("start", 0.0))
            end = format_srt_time(seg.get("end", 0.0))
            text = seg.get("text", "").strip()
            f.write(f"{idx}\n{start} --> {end}\n{text}\n\n")


def save_meta_json(data: dict, output_json: str, audio_path: str = "") -> None:
    """Save word-level metadata JSON compatible with Remotion & HyperFrames."""
    meta = {
        "audio_file": os.path.basename(audio_path),
        "duration": data.get("duration", 0.0),
        "text": data.get("text", ""),
        "words": [
            {
                "word": w.get("word", "").strip(),
                "start": round(w.get("start", 0.0), 3),
                "end": round(w.get("end", 0.0), 3),
            }
            for w in data.get("words", [])
        ],
        "segments": [
            {
                "id": s.get("id", 0),
                "start": round(s.get("start", 0.0), 3),
                "end": round(s.get("end", 0.0), 3),
                "text": s.get("text", "").strip(),
            }
            for s in data.get("segments", [])
        ],
    }
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
