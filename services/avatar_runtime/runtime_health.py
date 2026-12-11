"""Real Hardware, Binary & Avatar Runtime Telemetry (zero simulated metrics)."""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any

import psutil

from services.api.app.config import settings
from .avatar_preparation import resolve_musetalk_paths
from .tts_adapter import piper_model_available


def query_nvidia_gpu() -> dict[str, Any]:
    """Query actual GPU metrics from nvidia-smi."""
    smi = shutil.which("nvidia-smi")
    if not smi:
        return {"available": False, "error": "nvidia-smi not found"}
    try:
        out = subprocess.check_output(
            [
                smi,
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            stderr=subprocess.DEVNULL,
            timeout=5,
            text=True,
        ).strip()
        first_line = out.splitlines()[0] if out else ""
        parts = [p.strip() for p in first_line.split(",")]
        if len(parts) >= 5:
            return {
                "available": True,
                "name": parts[0],
                "gpu_utilization_pct": float(parts[1]),
                "vram_used_mb": float(parts[2]),
                "vram_total_mb": float(parts[3]),
                "vram_free_mb": round(float(parts[3]) - float(parts[2]), 1),
                "temperature_c": float(parts[4]),
            }
    except Exception as exc:
        return {"available": False, "error": str(exc)}
    return {"available": False, "error": "empty nvidia-smi output"}


def collect_runtime_health() -> dict[str, Any]:
    vm = psutil.virtual_memory()
    py_exe, muse_root, prep_dir = resolve_musetalk_paths()
    ffmpeg_ok = bool(shutil.which(settings.ffmpeg_executable or "ffmpeg") or shutil.which("ffmpeg"))
    blender_exe = settings.blender_executable or os.environ.get("BLENDER_EXECUTABLE") or shutil.which("blender") or ""
    piper_ok = piper_model_available()

    return {
        "gpu": query_nvidia_gpu(),
        "cpu_percent": psutil.cpu_percent(interval=0.05),
        "ram_used_mb": round(vm.used / (1024 * 1024), 1),
        "ram_total_mb": round(vm.total / (1024 * 1024), 1),
        "ffmpeg_available": ffmpeg_ok,
        "piper_offline_available": piper_ok,
        "musetalk_cuda_ready": bool(py_exe and muse_root and prep_dir),
        "musetalk_python": str(py_exe) if py_exe else None,
        "blender_executable": blender_exe or None,
    }
