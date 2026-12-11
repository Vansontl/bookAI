"""Windows .bat launcher helper for TLU SmartBook Studio."""
from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]


def _opener():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def find_port_state(start_port: int = 8000, end_port: int = 8010) -> str:
    op = _opener()
    for port in range(start_port, end_port + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            busy = sock.connect_ex(("127.0.0.1", port)) == 0
        if busy:
            try:
                with op.open(f"http://127.0.0.1:{port}/api/health", timeout=1) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    if data.get("service") == "TLU SmartBook Studio API":
                        return f"RUNNING:{port}"
            except Exception:
                continue
        else:
            return f"FREE:{port}"
    return "NONE:0"


def wait_and_open(port: int) -> None:
    op = _opener()
    url = f"http://127.0.0.1:{port}/"
    for _ in range(60):
        try:
            with op.open(f"http://127.0.0.1:{port}/api/health", timeout=1) as resp:
                if resp.status == 200:
                    webbrowser.open(url)
                    return
        except Exception:
            time.sleep(0.3)


def check_launch(port: int) -> int:
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    op = _opener()
    ok = False
    try:
        for _ in range(45):
            try:
                with op.open(f"http://127.0.0.1:{port}/api/health", timeout=2) as r_h:
                    health = json.loads(r_h.read().decode("utf-8"))
                with op.open(f"http://127.0.0.1:{port}/", timeout=2) as r_idx:
                    idx_ok = r_idx.status == 200
                if r_h.status == 200 and idx_ok and health.get("service") == "TLU SmartBook Studio API":
                    ok = True
                    break
            except Exception:
                time.sleep(0.3)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    print(f"[CHECK PASS] Verified TLU SmartBook Studio HTTP 200 on port {port}." if ok else "[CHECK FAIL]")
    return 0 if ok else 1


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--find-port", action="store_true")
    p.add_argument("--wait-open", type=int, default=0)
    p.add_argument("--check-port", type=int, default=0)
    args = p.parse_args()
    if args.find_port:
        print(find_port_state())
        return 0
    if args.wait_open:
        wait_and_open(args.wait_open)
        return 0
    if args.check_port:
        return check_launch(args.check_port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
