#!/usr/bin/env python3
"""
Service manager for VieNeu-TTS Docker container.
Provides lifecycle controls: status, start, stop, restart, voices.
"""
import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request

CONTAINER_NAME = "vieneu-tts-api-cpu"
HEALTH_URL = "http://localhost:8000/health"
VOICES_URL = "http://localhost:8000/v1/voices"


def get_docker_status() -> str:
    try:
        out = subprocess.check_output(
            ["docker", "inspect", "-f", "{{.State.Status}}", CONTAINER_NAME],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        return out
    except Exception:
        return "not_found"


def check_api() -> dict:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=3) as res:
            return json.loads(res.read().decode("utf-8"))
    except Exception:
        return {}


def cmd_status():
    d_status = get_docker_status()
    api_info = check_api()
    print(f"Container ({CONTAINER_NAME}): {d_status}")
    if api_info:
        print(f"API Service: Online (backend={api_info.get('backend')}, max_streams={api_info.get('max_streams')})")
    else:
        print("API Service: Offline / Not responding on :8000")


def cmd_start():
    d_status = get_docker_status()
    if d_status == "running":
        print(f"Container '{CONTAINER_NAME}' is already running.")
    elif d_status in ("exited", "created", "paused"):
        print(f"Starting container '{CONTAINER_NAME}'...")
        subprocess.run(["docker", "start", CONTAINER_NAME], check=True)
    else:
        print(f"Container '{CONTAINER_NAME}' does not exist. Please launch it via docker compose.")
        sys.exit(1)


def cmd_stop():
    d_status = get_docker_status()
    if d_status == "running":
        print(f"Stopping container '{CONTAINER_NAME}' to free RAM...")
        subprocess.run(["docker", "stop", CONTAINER_NAME], check=True)
    else:
        print(f"Container '{CONTAINER_NAME}' is already stopped ({d_status}).")


def cmd_voices():
    try:
        with urllib.request.urlopen(VOICES_URL, timeout=5) as res:
            data = json.loads(res.read().decode("utf-8"))
            voices = data.get("data", [])
            print(f"Available voices ({len(voices)} total):")
            for v in voices:
                print(f" - {v.get('name')} ({v.get('gender', 'unknown')}): {v.get('description', '')}")
    except Exception as e:
        sys.stderr.write(f"Cannot fetch voices. Ensure service is running: {e}\n")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Manage VieNeu-TTS service lifecycle.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Check container and API health status")
    sub.add_parser("doctor", help="Run full system diagnostic and check setup")
    sub.add_parser("start", help="Start the container")
    sub.add_parser("stop", help="Stop the container to save memory")
    sub.add_parser("voices", help="List all available voices")

    args = parser.parse_args()
    if args.command == "status":
        cmd_status()
    elif args.command == "doctor":
        from doctor import run_doctor
        run_doctor()
    elif args.command == "start":
        cmd_start()
    elif args.command == "stop":
        cmd_stop()
    elif args.command == "voices":
        cmd_voices()


if __name__ == "__main__":
    main()
