from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import Optional

PID_FILE = Path(".run/dev.pids.json")
PID_FILE.parent.mkdir(parents=True, exist_ok=True)


def _spawn(cmd: list[str], cwd: Optional[str] = None) -> subprocess.Popen:
    return subprocess.Popen(cmd, cwd=cwd or str(Path.cwd()))


def start(host: str, port: int) -> None:
    if PID_FILE.exists():
        print(f"PID file already exists at {PID_FILE}. If processes aren't running, run 'stop' to clean up.")

    # Start API server (uvicorn with factory)
    server_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "src.api.app:create_app",
        "--factory",
        "--host",
        host,
        "--port",
        str(port),
        "--reload",
    ]
    server_proc = _spawn(server_cmd)
    print(f"Started API server (PID {server_proc.pid})")

    # Start Celery worker (Windows requires solo pool)
    celery_cmd = [
        sys.executable,
        "-m",
        "celery",
        "-A",
        "src.celery_app:celery_app",
        "worker",
        "-l",
        "info",
        "-P",
        "solo",
    ]
    celery_proc = _spawn(celery_cmd)
    print(f"Started Celery worker (PID {celery_proc.pid})")

    data = {"server": server_proc.pid, "celery": celery_proc.pid}
    PID_FILE.write_text(json.dumps(data))
    print(f"PIDs written to {PID_FILE}")


def stop() -> None:
    if not PID_FILE.exists():
        print("No PID file found. Nothing to stop.")
        return

    data = json.loads(PID_FILE.read_text())
    for name in ("server", "celery"):
        pid = data.get(name)
        if not pid:
            continue
        try:
            if os.name == "nt":
                # Windows
                os.kill(pid, signal.SIGTERM)
            else:
                os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to {name} (PID {pid})")
        except Exception as e:
            print(f"Could not terminate {name} (PID {pid}): {e}")

    try:
        PID_FILE.unlink()
        print("PID file removed.")
    except Exception:
        pass


def status() -> None:
    if not PID_FILE.exists():
        print("No PID file found.")
        return
    data = json.loads(PID_FILE.read_text())
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run API server and Celery worker together.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start", help="Start server and celery")
    p_start.add_argument("--host", default="127.0.0.1")
    p_start.add_argument("--port", type=int, default=8000)

    sub.add_parser("stop", help="Stop both processes")
    sub.add_parser("status", help="Show stored PIDs")

    args = parser.parse_args()

    if args.cmd == "start":
        start(args.host, args.port)
    elif args.cmd == "stop":
        stop()
    elif args.cmd == "status":
        status()

