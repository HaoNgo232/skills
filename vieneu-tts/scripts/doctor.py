#!/usr/bin/env python3
"""
VieNeu-TTS Environment & Health Diagnostics (Doctor).
Checks local hardware, Docker state, API status, and provides automated setup.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.request

REPO_URL = "https://github.com/pnnbao97/VieNeu-TTS.git"
DEFAULT_INSTALL_DIR = os.path.expanduser(r"~/.gemini/antigravity/scratch/VieNeu-TTS")
CONTAINER_NAME = "vieneu-tts-api-cpu"
HEALTH_URL = "http://localhost:8000/health"


def run_cmd(cmd: list, cwd: str = None) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=cwd)
        return p.returncode, p.stdout.strip()
    except Exception as e:
        return -1, str(e)


def check_docker() -> bool:
    code, _ = run_cmd(["docker", "info"])
    return code == 0


def detect_hardware() -> dict:
    has_cuda = False
    try:
        code, _ = run_cmd(["nvidia-smi"])
        if code == 0:
            has_cuda = True
    except Exception:
        pass

    # CPU inspection
    cpu_name = platform.processor() or "Unknown CPU"
    has_vnni = False
    if sys.platform == "win32":
        code, out = run_cmd(["powershell", "-Command", "Get-CimInstance Win32_Processor | Select-Object -ExpandProperty Name"])
        if code == 0 and out:
            cpu_name = out.splitlines()[0].strip()

    # Heuristic for Intel 10th gen or older (lack VNNI)
    # AVX-VNNI exists from Alder Lake (12th gen+), AVX512-VNNI from Ice Lake / Xeon
    if "10750H" in cpu_name or "10th" in cpu_name:
        has_vnni = False

    return {
        "cpu": cpu_name,
        "has_cuda": has_cuda,
        "has_vnni": has_vnni,
        "recommended_precision": "fp32" if not has_vnni else "int8",
        "recommended_profile": "api-gpu" if has_cuda else "api-cpu",
    }


def check_container() -> str:
    code, out = run_cmd(["docker", "inspect", "-f", "{{.State.Status}}", CONTAINER_NAME])
    if code != 0:
        return "not_found"
    return out


def check_api() -> dict:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=3) as res:
            return json.loads(res.read().decode("utf-8"))
    except Exception:
        return {}


def run_doctor(auto_setup: bool = False):
    print("=== VieNeu-TTS Diagnostic Doctor ===")
    
    # 1. Docker check
    docker_ok = check_docker()
    print(f"[{'PASS' if docker_ok else 'FAIL'}] Docker Engine: {'Running' if docker_ok else 'Stopped / Not Installed'}")
    if not docker_ok:
        print(" -> Action required: Start Docker Desktop before proceeding.")
        return False

    # 2. Hardware check
    hw = detect_hardware()
    print(f"[INFO] CPU: {hw['cpu']}")
    print(f"[INFO] VNNI Support: {'Yes' if hw['has_vnni'] else 'No (Must use fp32 precision)'}")
    print(f"[INFO] GPU (CUDA): {'Available' if hw['has_cuda'] else 'None (CPU ONNX mode)'}")

    # 3. Container check
    c_status = check_container()
    print(f"[{'PASS' if c_status == 'running' else 'WARN'}] Container '{CONTAINER_NAME}': {c_status}")

    # 4. API check
    api = check_api()
    api_online = bool(api.get("status") == "ok")
    print(f"[{'PASS' if api_online else 'FAIL'}] HTTP API (:8000): {'Online' if api_online else 'Offline'}")

    # 5. Optional Alignment / Timestamps check
    try:
        from align import find_groq_key
        groq_key = find_groq_key()
    except Exception:
        groq_key = None

    if groq_key:
        print("[OPTIONAL: ENABLED] Groq Whisper Alignment (Word-level timestamps for video)")
        print(" -> Enabled: '--timestamps' generates .meta.json and .srt for Remotion/video pipelines.")
    else:
        print("[OPTIONAL: DISABLED] Groq Whisper Alignment (Word-level timestamps for video)")
        print(" -> Offline TTS & Voice Cloning work 100% without keys.")
        print(" -> To enable word-level timestamps: Set GROQ_API_KEY in ~/.agents/.env")

    if api_online:
        print("\nAll systems operational! VieNeu-TTS is ready to synthesize.")
        return True

    # Remediations
    if c_status == "exited":
        print("\nContainer exists but is stopped.")
        if auto_setup:
            print("Auto-healing: Starting container...")
            run_cmd(["docker", "start", CONTAINER_NAME])
            print("Container started. Please allow 10s for warmup.")
        else:
            print(" -> Run: python ~/.agents/skills/vieneu-tts/scripts/manage.py start")
        return False

    if c_status == "not_found":
        print("\nService has not been setup on this machine.")
        if auto_setup:
            print("Auto-setup: Initializing repository and building container...")
            setup_service(hw)
        else:
            print(" -> Run: python ~/.agents/skills/vieneu-tts/scripts/doctor.py --setup")
        return False

    return False


def setup_service(hw: dict, install_dir: str = DEFAULT_INSTALL_DIR):
    print(f"Cloning VieNeu-TTS repository into {install_dir}...")
    if not os.path.exists(install_dir):
        code, out = run_cmd(["git", "clone", REPO_URL, install_dir])
        if code != 0:
            print(f"Failed to clone repo: {out}")
            sys.exit(1)
    else:
        print("Repository already exists. Pulling latest changes...")
        run_cmd(["git", "pull"], cwd=install_dir)

    docker_dir = os.path.join(install_dir, "docker")
    env_path = os.path.join(docker_dir, ".env")
    precision = hw["recommended_precision"]
    
    env_content = f"""VIENEU_PRECISION={precision}
VIENEU_WATERMARK=0
VIENEU_MAX_STREAMS=1
VIENEU_QUEUE=4
VIENEU_QUEUE_TIMEOUT=15
PORT=8000
API_PORT=8000
"""
    with open(env_path, "w", encoding="utf-8") as f:
        f.write(env_content)
    print(f"Configured .env with precision={precision}")

    print("Building and launching container via docker compose...")
    profile = hw["recommended_profile"]
    code, out = run_cmd(
        ["docker", "compose", "-f", "docker/docker-compose.yml", "--profile", profile, "up", "-d", "--build"],
        cwd=install_dir,
    )
    if code != 0:
        print(f"Docker Compose failed: {out}")
        sys.exit(1)

    print("Fixing cache volume permissions...")
    run_cmd(["docker", "run", "--rm", "-v", "docker_huggingface_cache:/cache", "alpine", "chown", "-R", "1000:1000", "/cache"])
    run_cmd(["docker", "restart", CONTAINER_NAME])

    print("Setup completed! Container is starting and downloading weights.")
    print("Check health with: python ~/.agents/skills/vieneu-tts/scripts/doctor.py")


def main():
    parser = argparse.ArgumentParser(description="VieNeu-TTS Doctor & Setup Utility")
    parser.add_argument("--setup", action="store_true", help="Automatically install and configure if missing")
    args = parser.parse_args()

    run_doctor(auto_setup=args.setup)


if __name__ == "__main__":
    main()
