"""Real Blender 3D Factory Render Worker.

Validates SceneSpec against JSON Schema, executes Blender 4.5+ LTS in background
mode inside restricted project paths, streams real frame progress from Blender/FFmpeg
logs into RenderJob records, and never fakes progress.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

import jsonschema

from services.api.app.config import ROOT_DIR, settings
from services.api.app.database import SessionLocal
from services.api.app.models import RenderJob, SceneSpecRecord


SCENE_SCHEMA_PATH = ROOT_DIR / "packages" / "schemas" / "scene_spec.schema.json"
STORYBOARD_SCHEMA_PATH = ROOT_DIR / "packages" / "schemas" / "storyboard.schema.json"
BUILD_SCENE_SCRIPT = ROOT_DIR / "blender" / "pipeline" / "build_scene.py"

_ACTIVE_PROCS: dict[str, subprocess.Popen[str]] = {}
_LOCK = threading.Lock()


def find_blender_exe() -> str | None:
    if settings.blender_executable and Path(settings.blender_executable).exists():
        return settings.blender_executable
    env_b = os.environ.get("BLENDER_EXECUTABLE", "").strip()
    if env_b and Path(env_b).exists():
        return env_b
    for candidate in [
        Path(r"D:\AI_nenmong\tools\blender-4.5.17-windows-x64\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"),
    ]:
        if candidate.exists():
            return str(candidate)
    return None


def validate_scene_spec(spec: dict[str, Any]) -> None:
    schema = json.loads(SCENE_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=spec, schema=schema)


def validate_storyboard(sb: dict[str, Any]) -> None:
    schema = json.loads(STORYBOARD_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=sb, schema=schema)


def _update_job(job_id: str, **kwargs: Any) -> None:
    db = SessionLocal()
    try:
        job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
        if not job:
            return
        for k, v in kwargs.items():
            setattr(job, k, v)
        db.commit()
    finally:
        db.close()


def run_render_job_thread(job_id: str, resume: bool = False) -> None:
    db = SessionLocal()
    try:
        job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
        if not job:
            return
        scene_rec = db.query(SceneSpecRecord).filter(SceneSpecRecord.id == job.scene_spec_id).first()
        if not scene_rec:
            _update_job(job_id, status="failed", error_message="Không tìm thấy SceneSpec.")
            return
        spec = scene_rec.spec_json
        storyboard = scene_rec.storyboard_json
        profile = job.profile_name
    finally:
        db.close()

    try:
        _update_job(job_id, status="preparing", progress_pct=5)
        validate_scene_spec(spec)
        if storyboard:
            validate_storyboard(storyboard)

        blender_exe = find_blender_exe()
        if not blender_exe:
            _update_job(
                job_id,
                status="failed",
                error_message="Không tìm thấy BLENDER_EXECUTABLE hợp lệ trên máy render.",
            )
            return

        safe_scene_id = re.sub(r"[^a-zA-Z0-9_\-]", "_", spec["scene_id"])
        job_dir = (settings.jobs_path / safe_scene_id / job_id).resolve()
        if not job_dir.is_relative_to(settings.jobs_path.resolve()):
            _update_job(job_id, status="failed", error_message="Đường dẫn job không hợp lệ.")
            return
        job_dir.mkdir(parents=True, exist_ok=True)

        out_dir = (settings.storage_path / "models" / safe_scene_id).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        video_dir = (settings.storage_path / "videos").resolve()
        video_dir.mkdir(parents=True, exist_ok=True)

        spec_path = job_dir / "scene_spec.json"
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        if storyboard:
            (job_dir / "storyboard.json").write_text(
                json.dumps(storyboard, ensure_ascii=False, indent=2), encoding="utf-8"
            )

        manifest_job = {
            "job_id": job_id,
            "scene_id": safe_scene_id,
            "profile": profile,
            "resume": resume,
            "scene_spec_path": str(spec_path),
            "storyboard_path": str(job_dir / "storyboard.json") if storyboard else None,
            "output_dir": str(out_dir),
            "video_dir": str(video_dir),
            "frames_dir": str(job_dir / "frames"),
        }
        job_manifest_path = job_dir / "job_manifest.json"
        job_manifest_path.write_text(json.dumps(manifest_job, ensure_ascii=False, indent=2), encoding="utf-8")
        log_path = job_dir / "render_log.txt"

        total_frames = max(1, max((s.get("frame_end", 1) for s in spec.get("stages", [])), default=60))
        _update_job(
            job_id,
            status="building_scene",
            progress_pct=12,
            total_frames=total_frames,
            log_path=str(log_path.relative_to(ROOT_DIR)),
            output_dir=str(out_dir.relative_to(ROOT_DIR)),
        )

        cmd = [
            blender_exe,
            "--background",
            "--python-exit-code",
            "1",
            "--python",
            str(BUILD_SCENE_SCRIPT),
            "--",
            "--job",
            str(job_manifest_path),
        ]

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(ROOT_DIR),
        )
        with _LOCK:
            _ACTIVE_PROCS[job_id] = proc

        with log_path.open("a", encoding="utf-8") as lf:
            lf.write(f"=== Render Job {job_id} ({profile}) started {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            assert proc.stdout is not None
            for line in proc.stdout:
                lf.write(line)
                lf.flush()
                if "STATUS:PREVIEW_READY" in line:
                    _update_job(job_id, status="preview_ready", progress_pct=25)
                elif "STATUS:RENDERING" in line:
                    _update_job(job_id, status="rendering", progress_pct=30)
                elif "STATUS:ENCODING" in line:
                    _update_job(job_id, status="encoding", progress_pct=88)
                elif "STATUS:VALIDATING" in line:
                    _update_job(job_id, status="validating", progress_pct=94)
                m_fra = re.search(r"Fra:(\d+)", line) or re.search(r"RENDER_FRAME:(\d+)/(\d+)", line)
                if m_fra:
                    cur = int(m_fra.group(1))
                    tot = int(m_fra.group(2)) if m_fra.lastindex and m_fra.lastindex >= 2 else total_frames
                    pct = min(86, 30 + int((cur / max(tot, 1)) * 55))
                    _update_job(job_id, current_frame=cur, total_frames=tot, progress_pct=pct)

        rc = proc.wait()
        with _LOCK:
            _ACTIVE_PROCS.pop(job_id, None)

        # Check cancelled flag
        db_check = SessionLocal()
        try:
            cur_job = db_check.query(RenderJob).filter(RenderJob.id == job_id).first()
            if cur_job and cur_job.status == "cancelled":
                return
        finally:
            db_check.close()

        if rc != 0:
            _update_job(job_id, status="failed", error_message=f"Blender kết thúc với mã lỗi {rc}. Xem render_log.txt.")
            return

        # Collect outputs
        manifest_out_file = out_dir / "asset_manifest.json"
        outputs = json.loads(manifest_out_file.read_text(encoding="utf-8")) if manifest_out_file.exists() else {}
        _update_job(job_id, status="completed", progress_pct=100, current_frame=total_frames, outputs_json=outputs)
    except Exception as exc:
        _update_job(job_id, status="failed", error_message=str(exc))


def enqueue_render_job(job_id: str, resume: bool = False) -> None:
    t = threading.Thread(target=run_render_job_thread, args=(job_id, resume), daemon=True)
    t.start()


def cancel_render_job(job_id: str) -> bool:
    with _LOCK:
        proc = _ACTIVE_PROCS.get(job_id)
    if proc and proc.poll() is None:
        proc.terminate()
    _update_job(job_id, status="cancelled")
    return True
