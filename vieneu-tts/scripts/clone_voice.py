#!/usr/bin/env python3
"""
CLI tool to enroll a new voice into VieNeu-TTS using an audio reference clip (3-8 seconds).
Zero external dependencies (uses standard library urllib).
"""
import argparse
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

DEFAULT_VOICES_URL = os.environ.get("VIENEU_VOICES_URL", "http://localhost:8000/v1/voices")
HEALTH_URL = os.environ.get("VIENEU_HEALTH_URL", "http://localhost:8000/health")


def check_service() -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=3) as res:
            return res.status == 200
    except Exception:
        return False


def enroll_voice(name: str, file_path: str, description: str = "", api_url: str = DEFAULT_VOICES_URL) -> None:
    if not os.path.isfile(file_path):
        sys.stderr.write(f"Error: Audio file not found at {file_path}\n")
        sys.exit(1)

    if not check_service():
        try:
            from manage import ensure_service
            if not ensure_service(verbose=True):
                raise RuntimeError("service did not become healthy")
        except Exception as e:
            sys.stderr.write(f"VieNeu-TTS auto-start failed: {e}\n")
            sys.exit(1)

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
    filename = os.path.basename(file_path)
    mime_type = mimetypes.guess_type(filename)[0] or "audio/wav"

    body = bytearray()

    # Part: name
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="name"\r\n\r\n{name}\r\n'.encode("utf-8"))

    # Part: description
    if description:
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="description"\r\n\r\n{description}\r\n'.encode("utf-8"))

    # Part: denoise
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="denoise"\r\n\r\ntrue\r\n')

    # Part: file
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
    )
    body.extend(file_bytes)
    body.extend(b"\r\n")

    # End boundary
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(
        api_url,
        data=bytes(body),
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "VieNeu-CLI",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            res_data = res.read().decode("utf-8")
            print(f"Enrolled voice '{name}' successfully:")
            print(res_data)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"HTTP Error {e.code}: {e.read().decode('utf-8', errors='ignore')}\n")
        sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"Failed to enroll voice: {e}\n")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Enroll a reference audio clip as a cloned voice in VieNeu-TTS.")
    parser.add_argument("--name", "-n", required=True, help="Voice name to assign (letters, digits, spaces, -, _)")
    parser.add_argument("--file", "-f", required=True, help="Path to 3-8s audio clip (.wav, .mp3, etc.)")
    parser.add_argument("--description", "-d", default="", help="Optional description of the voice")
    parser.add_argument("--url", default=DEFAULT_VOICES_URL, help="Custom /v1/voices endpoint URL")

    args = parser.parse_args()
    enroll_voice(name=args.name, file_path=args.file, description=args.description, api_url=args.url)


if __name__ == "__main__":
    main()
