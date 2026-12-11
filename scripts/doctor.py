"""Environment diagnostic CLI (`doctor`) for TLU SmartBook Studio."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


def find_blender_executable() -> str | None:
    env_val = os.environ.get("BLENDER_EXECUTABLE", "").strip()
    if env_val and Path(env_val).exists():
        return env_val
    which_val = shutil.which("blender")
    if which_val:
        return which_val
    candidates = [
        Path(r"D:\AI_nenmong\tools\blender-4.5.17-windows-x64\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"),
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def check_blender(blender_exe: str | None) -> dict[str, Any]:
    if not blender_exe:
        return {
            "status": "missing",
            "executable": None,
            "message": "Blender executable not found. Set BLENDER_EXECUTABLE in .env or install Blender 4.2/4.5 LTS.",
        }
    try:
        ver_proc = subprocess.run(
            [blender_exe, "--version"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        expr = (
            "import bpy; "
            "engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; "
            "prefs = bpy.context.preferences.addons['cycles'].preferences; "
            "prefs.refresh_devices(); "
            "devs = [{'name': d.name, 'type': d.type, 'use': bool(d.use)} for d in prefs.devices]; "
            "import json; print('DOCTOR_JSON:' + json.dumps({'version': bpy.app.version_string, 'engines': engines, 'cycles_devices': devs}))"
        )
        probe_proc = subprocess.run(
            [blender_exe, "--background", "--python-expr", expr],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        parsed = {}
        for line in probe_proc.stdout.splitlines():
            if line.startswith("DOCTOR_JSON:"):
                parsed = json.loads(line.split("DOCTOR_JSON:", 1)[1])
                break
        return {
            "status": "ok" if ver_proc.returncode == 0 and parsed else "error",
            "executable": blender_exe,
            "version_output": ver_proc.stdout.splitlines()[0] if ver_proc.stdout else "",
            "background_mode": probe_proc.returncode == 0 and bool(parsed),
            "engines": parsed.get("engines", []),
            "cycles_devices": parsed.get("cycles_devices", []),
        }
    except Exception as exc:
        return {"status": "error", "executable": blender_exe, "error": str(exc)}


def check_command(cmd: list[str], name: str) -> dict[str, Any]:
    exe = shutil.which(cmd[0])
    if not exe:
        return {"status": "missing", "name": name}
    try:
        p = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=15, check=False)
        first_line = (p.stdout or p.stderr).splitlines()[0] if (p.stdout or p.stderr) else ""
        return {"status": "ok" if p.returncode == 0 else "error", "executable": exe, "version": first_line}
    except Exception as exc:
        return {"status": "error", "name": name, "error": str(exc)}


def check_gpu_windows() -> dict[str, Any]:
    nvsmi = shutil.which("nvidia-smi")
    if nvsmi:
        p = subprocess.run(
            [nvsmi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if p.returncode == 0 and p.stdout.strip():
            return {"status": "ok", "gpus": [line.strip() for line in p.stdout.strip().splitlines()]}
    return {"status": "unknown", "gpus": []}


def check_python_packages() -> dict[str, str]:
    required = [
        "fastapi", "uvicorn", "sqlalchemy", "alembic", "pydantic",
        "docx", "pymupdf", "openpyxl", "PIL", "jsonschema", "pptx",
        "bcrypt", "jwt", "httpx", "pytest",
    ]
    results = {}
    for mod in required:
        try:
            __import__(mod)
            results[mod] = "ok"
        except ImportError:
            results[mod] = "missing"
    return results


def check_source_documents() -> dict[str, Any]:
    src = ROOT_DIR / "source_documents" / "foundation_engineering"
    expected = [f"02-02-2026- GT cong nghe xu ly nen mong-C{i}.docx" for i in range(1, 7)]
    found = {name: (src / name).exists() for name in expected}
    return {
        "path": str(src),
        "all_present": all(found.values()),
        "files": found,
    }


def check_ms_word() -> dict[str, Any]:
    if platform.system() != "Windows":
        return {"status": "not_windows"}
    candidates = [
        Path(r"C:\Program Files\Microsoft Office\Root\Office16\WINWORD.EXE"),
        Path(r"C:\Program Files (x86)\Microsoft Office\Root\Office16\WINWORD.EXE"),
    ]
    for c in candidates:
        if c.exists():
            return {"status": "ok", "executable": str(c)}
    return {"status": "missing"}


def run_doctor() -> dict[str, Any]:
    load_dotenv(ROOT_DIR / ".env")
    disk = shutil.disk_usage(ROOT_DIR)
    ram_gb = None
    if platform.system() == "Windows":
        try:
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            ram_gb = round(stat.ullTotalPhys / (1024 ** 3), 2)
        except Exception:
            ram_gb = None

    blender_exe = find_blender_executable()
    report = {
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "cpu_count": os.cpu_count(),
            "ram_gb": ram_gb,
            "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        },
        "python": {"executable": sys.executable, "version": platform.python_version(), "packages": check_python_packages()},
        "node": check_command(["node", "-v"], "node"),
        "npm": check_command(["npm", "-v"], "npm"),
        "ffmpeg": check_command([os.environ.get("FFMPEG_EXECUTABLE", "ffmpeg"), "-version"], "ffmpeg"),
        "gpu": check_gpu_windows(),
        "blender": check_blender(blender_exe),
        "ms_word": check_ms_word(),
        "source_documents": check_source_documents(),
    }
    report["recommended_render_profile"] = (
        "standard" if (report["gpu"]["status"] == "ok" and (ram_gb or 0) >= 16) else "draft"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="TLU SmartBook Studio Environment Doctor")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()
    report = run_doctor()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("=== TLU SmartBook Studio Doctor ===")
        p = report["platform"]
        print(f"OS: {p['system']} {p['release']} ({p['machine']}) | CPU: {p['cpu_count']} cores | RAM: {p['ram_gb']} GB | Disk Free: {p['disk_free_gb']} GB")
        print(f"Python: {report['python']['version']} ({report['python']['executable']})")
        missing_pkgs = [k for k, v in report["python"]["packages"].items() if v != "ok"]
        print(f"Python Packages: {'all ok' if not missing_pkgs else 'MISSING: ' + ', '.join(missing_pkgs)}")
        print(f"Node: {report['node'].get('version', report['node']['status'])} | npm: {report['npm'].get('version', report['npm']['status'])}")
        print(f"FFmpeg: {report['ffmpeg'].get('version', report['ffmpeg']['status'])}")
        print(f"GPU: {report['gpu'].get('gpus') or report['gpu']['status']}")
        b = report["blender"]
        print(f"Blender: {b.get('version_output', b['status'])} | BG={b.get('background_mode')} | Engines={b.get('engines')}")
        print(f"MS Word: {report['ms_word'].get('executable', report['ms_word']['status'])}")
        print(f"Source Docs (6 DOCX): {'ALL PRESENT' if report['source_documents']['all_present'] else 'INCOMPLETE'}")
        print(f"Recommended Render Profile: {report['recommended_render_profile']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
