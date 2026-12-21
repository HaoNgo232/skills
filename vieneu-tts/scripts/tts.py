#!/usr/bin/env python3
"""
CLI client for VieNeu-TTS OpenAI-compatible speech endpoint.
Zero external dependencies (uses standard library urllib).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_API_URL = os.environ.get("VIENEU_API_URL", "http://localhost:8000/v1/audio/speech")
HEALTH_URL = os.environ.get("VIENEU_HEALTH_URL", "http://localhost:8000/health")


def check_service() -> bool:
    try:
        req = urllib.request.Request(HEALTH_URL, headers={"User-Agent": "VieNeu-CLI"})
        with urllib.request.urlopen(req, timeout=3) as res:
            return res.status == 200
    except Exception:
        return False


def synthesize(
    text: str,
    voice: str = "Mai Anh",
    output_path: str = "speech.wav",
    sample_rate: int = 48000,
    response_format: str = "wav",
    api_url: str = DEFAULT_API_URL,
    timestamps: bool = False,
    srt: bool = False,
) -> None:
    if not check_service():
        try:
            from manage import ensure_service
            if not ensure_service(verbose=True):
                raise RuntimeError("service did not become healthy")
        except Exception as e:
            sys.stderr.write(
                "ERROR: VieNeu-TTS service is not reachable at http://localhost:8000.\n"
                f"Auto-start failed: {e}\n"
                "Run 'python ~/.agents/skills/vieneu-tts/scripts/manage.py start' manually.\n"
            )
            sys.exit(1)
        if not check_service():
            sys.stderr.write(
                "ERROR: VieNeu-TTS auto-start finished but the API is not healthy.\n"
            )
            sys.exit(1)

    payload = {
        "model": "vieneu-v3-turbo",
        "input": text,
        "voice": voice,
        "response_format": response_format,
        "sample_rate": sample_rate,
    }

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "VieNeu-CLI",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            if res.status != 200:
                sys.stderr.write(f"HTTP Error {res.status}: {res.read().decode()}\n")
                sys.exit(1)

            out_dir = os.path.dirname(os.path.abspath(output_path))
            if out_dir and not os.path.exists(out_dir):
                os.makedirs(out_dir, exist_ok=True)

            with open(output_path, "wb") as f:
                while True:
                    chunk = res.read(4096)
                    if not chunk:
                        break
                    f.write(chunk)

            size = os.path.getsize(output_path)
            print(f"Synthesized: {output_path} ({size:,} bytes, voice={voice})")

            # Optional alignment for video timestamps
            if timestamps or srt:
                try:
                    from align import extract_word_timestamps, save_meta_json, save_srt
                    print("Extracting word-level timestamps via Groq Whisper...")
                    align_data = extract_word_timestamps(output_path)
                    base, _ = os.path.splitext(output_path)

                    if timestamps:
                        meta_file = f"{base}.meta.json"
                        save_meta_json(align_data, meta_file, output_path)
                        word_count = len(align_data.get("words", []))
                        print(f"Generated metadata: {meta_file} ({word_count} words)")

                    if srt:
                        srt_file = f"{base}.srt"
                        save_srt(align_data, srt_file)
                        print(f"Generated subtitles: {srt_file}")
                except Exception as e:
                    sys.stderr.write(f"Alignment warning: Could not generate timestamps: {e}\n")
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"HTTP Error {e.code}: {e.read().decode('utf-8', errors='ignore')}\n")
        sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"Failed to generate speech: {e}\n")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="VieNeu-TTS text-to-speech synthesis client.")
    parser.add_argument("--text", "-t", required=True, help="Vietnamese text to synthesize (supports emotion tags like [cười])")
    parser.add_argument("--voice", "-v", default="Mai Anh", help="Voice preset name (default: 'Mai Anh')")
    parser.add_argument("--out", "-o", default="speech.wav", help="Output audio file path (.wav)")
    parser.add_argument("--sample-rate", "-r", type=int, default=48000, choices=[8000, 16000, 24000, 48000], help="Sample rate in Hz")
    parser.add_argument("--format", "-f", default="wav", choices=["wav", "pcm"], help="Audio format")
    parser.add_argument("--url", default=DEFAULT_API_URL, help="Custom API endpoint URL")
    parser.add_argument("--timestamps", action="store_true", help="Extract word-level timestamps to <out>.meta.json (requires GROQ_API_KEY)")
    parser.add_argument("--srt", action="store_true", help="Generate <out>.srt subtitle file (requires GROQ_API_KEY)")

    args = parser.parse_args()
    synthesize(
        text=args.text,
        voice=args.voice,
        output_path=args.out,
        sample_rate=args.sample_rate,
        response_format=args.format,
        api_url=args.url,
        timestamps=args.timestamps,
        srt=args.srt,
    )


if __name__ == "__main__":
    main()
