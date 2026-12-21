#!/usr/bin/env python3
"""
Service manager for VieNeu-TTS Docker container.
Provides lifecycle controls: status, start, stop, restart, voices.

On-demand mode:
- start: starts Docker Desktop if needed, then starts the container and waits
  until the API is healthy.
- stop: stops the container, quits Docker Desktop and shuts down WSL2 to give
  the RAM back to Windows (use --container-only to keep Docker running).
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

CONTAINER_NAME = "vieneu-tts-api-cpu"
HEALTH_URL = "http://localhost:8000/health"
VOICES_URL = "http://localhost:8000/v1/voices"
DOCKER_DESKTOP_EXE = os.environ.get(
    "DOCKER_DESKTOP_EXE", r"C:\Program Files\Docker\Docker\Docker Desktop.exe"
)
DOCKER_START_TIMEOUT = 120
API_START_TIMEOUT = 90


def docker_ready() -> bool:
    try:
        return (
            subprocess.run(
                ["docker", "info"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
            ).returncode
            == 0
        )
    except Exception:
        return False


def ensure_docker_daemon(verbose: bool = True) -> bool:
    if docker_ready():
        return True
    if verbose:
        print(
            "Docker Desktop is not running. Starting it (can take 20-40s)...",
            flush=True,
        )
    if not os.path.isfile(DOCKER_DESKTOP_EXE):
        sys.stderr.write(f"Cannot find Docker Desktop at: {DOCKER_DESKTOP_EXE}\n")
        return False
    try:
        subprocess.Popen(
            [DOCKER_DESKTOP_EXE],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as e:
        sys.stderr.write(f"Failed to start Docker Desktop: {e}\n")
        return False
    deadline = time.time() + DOCKER_START_TIMEOUT
    while time.time() < deadline:
        if docker_ready():
            return True
        time.sleep(2)
    sys.stderr.write("Timed out waiting for Docker Engine.\n")
    return False


def get_docker_status() -> str:
    if not docker_ready():
        return "docker_stopped"
    try:
        out = subprocess.check_output(
            ["docker", "inspect", "-f", "{{.State.Status}}", CONTAINER_NAME],
            stderr=subprocess.DEVNULL,
            timeout=15,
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


def wait_for_api(timeout: int = API_START_TIMEOUT, verbose: bool = True) -> bool:
    if verbose:
        print("Waiting for VieNeu-TTS API on :8000 (warmup ~10-15s)...", flush=True)
    deadline = time.time() + timeout
    while time.time() < deadline:
        if check_api():
            if verbose:
                print("VieNeu-TTS API is online.", flush=True)
            return True
        time.sleep(1.5)
    return False


def start_service(verbose: bool = True, timeout: int = API_START_TIMEOUT) -> bool:
    if check_api():
        if verbose:
            print("VieNeu-TTS API is already online.")
        return True

    if not ensure_docker_daemon(verbose=verbose):
        return False

    d_status = get_docker_status()
    if d_status == "running":
        if verbose:
            print(f"Container '{CONTAINER_NAME}' is running; waiting for API...")
    elif d_status in ("exited", "created", "paused"):
        if verbose:
            print(f"Starting container '{CONTAINER_NAME}'...", flush=True)
        r = subprocess.run(
            ["docker", "start", CONTAINER_NAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=60,
        )
        if r.returncode != 0:
            sys.stderr.write(
                "Failed to start container: "
                + r.stderr.decode("utf-8", errors="ignore").strip()
                + "\n"
            )
            return False
    else:
        sys.stderr.write(
            f"Container '{CONTAINER_NAME}' does not exist. Please launch it via docker compose.\n"
        )
        return False

    if wait_for_api(timeout=timeout, verbose=verbose):
        return True
    sys.stderr.write("Timed out waiting for the VieNeu-TTS API to become healthy.\n")
    return False


def ensure_service(verbose: bool = False) -> bool:
    """Return True if the API is (or becomes) available."""
    if check_api():
        return True
    return start_service(verbose=verbose)


def _running_wsl_distros() -> list:
    try:
        out = subprocess.check_output(
            ["wsl", "-l", "--running", "--quiet"],
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
        text = out.decode("utf-16le", errors="ignore").replace("\x00", "")
        return [line.strip() for line in text.splitlines() if line.strip()]
    except Exception:
        return []


def stop_service(verbose: bool = True, stop_desktop: bool = True) -> bool:
    ok = True
    d_status = get_docker_status()
    if d_status == "running":
        if verbose:
            print(f"Stopping container '{CONTAINER_NAME}' to free RAM...", flush=True)
        r = subprocess.run(
            ["docker", "stop", "-t", "20", CONTAINER_NAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=40,
        )
        if r.returncode != 0:
            ok = False
            sys.stderr.write(
                "Failed to stop container: "
                + r.stderr.decode("utf-8", errors="ignore").strip()
                + "\n"
            )
    elif d_status == "docker_stopped":
        if verbose:
            print("Docker Desktop is already stopped.")
    else:
        if verbose:
            print(f"Container '{CONTAINER_NAME}' is already stopped ({d_status}).")

    if not stop_desktop:
        return ok

    if docker_ready():
        if verbose:
            print("Stopping Docker Desktop...", flush=True)
        try:
            subprocess.run(
                ["docker", "desktop", "stop", "--timeout", "30"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=60,
            )
        except Exception:
            pass

    distros = _running_wsl_distros()
    others = [d for d in distros if d.lower() != "docker-desktop"]
    if not others:
        if verbose:
            print("Shutting down WSL2 to release VM memory...", flush=True)
        try:
            subprocess.run(
                ["wsl", "--shutdown"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=30,
            )
        except Exception:
            pass
    elif verbose:
        print(f"Other WSL distros are running ({', '.join(others)}); skipping 'wsl --shutdown'.")

    return ok


def cmd_status():
    d_status = get_docker_status()
    api_info = check_api()
    if d_status == "docker_stopped":
        print("Docker Desktop: stopped")
    print(f"Container ({CONTAINER_NAME}): {d_status}")
    if api_info:
        print(f"API Service: Online (backend={api_info.get('backend')}, max_streams={api_info.get('max_streams')})")
    else:
        print("API Service: Offline / Not responding on :8000")


def cmd_start():
    if not start_service(verbose=True):
        sys.exit(1)


def cmd_stop(stop_desktop: bool = True):
    if not stop_service(verbose=True, stop_desktop=stop_desktop):
        sys.exit(1)


def cmd_voices():
    if not check_api():
        start_service(verbose=False)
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
    sub.add_parser("start", help="Start Docker Desktop + container on demand")
    stop_parser = sub.add_parser(
        "stop", help="Stop container, Docker Desktop and WSL2 to free RAM"
    )
    stop_parser.add_argument(
        "--container-only",
        action="store_true",
        help="Only stop the container, keep Docker Desktop running",
    )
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
        cmd_stop(stop_desktop=not args.container_only)
    elif args.command == "voices":
        cmd_voices()


if __name__ == "__main__":
    main()
