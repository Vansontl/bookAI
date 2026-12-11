"""Hybrid 3-Mode Lipsync Provider: Pre-rendered MuseTalk, Streaming Chunks, and Viseme Bank."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.config import settings
from services.api.app.audio_tickets import issue_audio_ticket
from services.api.app.models import AvatarRenderJob, AvatarRenderOutput
from .avatar_cache import (
    CACHE_ENGINE_VERSION,
    build_cache_key,
    cache_storage_path,
    lookup_cache,
    store_cache_entry,
)
from .avatar_preparation import resolve_musetalk_paths
from .avatar_registry import DEFAULT_AVATAR_CODE, avatar_root_dir
from .job_manager import acquire_gpu_slot
from .streaming_manager import StreamSession, split_semantic_chunks
from .tts_adapter import VOICE_VERSION, synthesize_avatar_speech


def measure_av_sync(mp4_path: Path) -> dict[str, Any]:
    """Measure real audio/video stream offsets and container integrity using ffprobe."""
    if not mp4_path.is_file():
        return {"ok": False, "error": "missing_file"}
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_type,codec_name,start_time,duration,nb_frames,r_frame_rate,width,height",
                "-of", "json", str(mp4_path),
            ],
            stderr=subprocess.DEVNULL,
            timeout=10,
            text=True,
        )
        streams = json.loads(out).get("streams", [])
        v = next((s for s in streams if s.get("codec_type") == "video"), None)
        a = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if not v or not a:
            return {"ok": False, "error": "missing_av_stream"}
        v_start = float(v.get("start_time") or 0.0)
        a_start = float(a.get("start_time") or 0.0)
        v_dur = float(v.get("duration") or 0.0)
        a_dur = float(a.get("duration") or 0.0)
        start_skew_ms = round(abs(v_start - a_start) * 1000.0, 2)
        dur_delta_ms = round(abs(v_dur - a_dur) * 1000.0, 2)
        return {
            "ok": True,
            "video_codec": v.get("codec_name"),
            "audio_codec": a.get("codec_name"),
            "resolution": f"{v.get('width')}x{v.get('height')}",
            "fps": v.get("r_frame_rate"),
            "video_duration_sec": round(v_dur, 3),
            "audio_duration_sec": round(a_dur, 3),
            "start_offset_ms": start_skew_ms,
            "duration_delta_ms": dur_delta_ms,
            "within_target_100ms": start_skew_ms <= 100.0 and dur_delta_ms <= 120.0,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def write_vtt_file(chunks: list[dict[str, Any]], out_vtt: Path) -> Path:
    def _fmt(t: float) -> str:
        hrs = int(t // 3600)
        mins = int((t % 3600) // 60)
        secs = t % 60.0
        return f"{hrs:02d}:{mins:02d}:{secs:06.3f}"

    lines = ["WEBVTT", ""]
    for idx, ch in enumerate(chunks, start=1):
        lines.append(str(idx))
        lines.append(f"{_fmt(float(ch['start_sec']))} --> {_fmt(float(ch['end_sec']))}")
        lines.append(str(ch["text"]))
        lines.append("")
    out_vtt.write_text("\n".join(lines), encoding="utf-8")
    return out_vtt


def run_musetalk_batch(jobs: list[dict[str, str]], *, batch_size: int = 4, timeout: int = 900) -> dict[str, Any]:
    py_exe, muse_root, prep_dir = resolve_musetalk_paths()
    if not (py_exe and muse_root and prep_dir):
        raise RuntimeError("MuseTalk 1.5 runtime or prepared avatar tensors unavailable.")

    ffmpeg_exe = shutil.which(settings.ffmpeg_executable or "ffmpeg") or shutil.which("ffmpeg") or "ffmpeg"
    worker_script = Path(__file__).resolve().parent / "musetalk_cli_worker.py"
    flow_video = avatar_root_dir(DEFAULT_AVATAR_CODE) / "states" / "speaking_neutral.mp4"
    if not flow_video.is_file():
        flow_video = avatar_root_dir(DEFAULT_AVATAR_CODE) / "states" / "idle.mp4"

    with tempfile.TemporaryDirectory() as tmpd:
        job_json = Path(tmpd) / "jobs.json"
        out_report = Path(tmpd) / "report.json"
        job_json.write_text(json.dumps({"jobs": jobs}, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [
                str(py_exe),
                str(worker_script),
                "--muse-root", str(muse_root),
                "--avatar-id", settings.musetalk_avatar_id or "tlu_avatar_v94_stream",
                "--video-path", str(flow_video),
                "--job-json", str(job_json),
                "--out-report", str(out_report),
                "--ffmpeg-exe", ffmpeg_exe,
                "--batch-size", str(batch_size),
                "--fps", "25",
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode != 0 or not out_report.is_file():
            raise RuntimeError(
                f"MuseTalk CUDA worker failed (rc={proc.returncode}): {proc.stderr[-800:] or proc.stdout[-800:]}"
            )
        return json.loads(out_report.read_text(encoding="utf-8"))


def generate_avatar_speech_response(
    db: Session,
    *,
    original_text: str,
    mode: str = "auto",
    avatar_id: str = DEFAULT_AVATAR_CODE,
    avatar_version: str = "v1.0-flow",
    book_id: str | None = None,
    book_version_id: str | None = None,
    content_id: str | None = None,
    access_scope: str = "authenticated",
    is_personal: bool = True,
    owner_user_id: str | None = None,
    rate: float = 1.0,
    printed_page: int | None = None,
    prefer_edge: bool = False,
) -> dict[str, Any]:
    tts = synthesize_avatar_speech(
        original_text,
        voice_id=VOICE_VERSION,
        rate=rate,
        printed_page=printed_page,
        prefer_edge=prefer_edge,
    )
    raw_audio_url = tts["audio_url"]
    if owner_user_id:
        filename = Path(tts["wav_path"]).name
        ticket = issue_audio_ticket(settings.jwt_secret_key, filename, owner_user_id, book_id)
        tts["audio_url"] = f"/api/v1/avatar/tts/{filename}?ticket={ticket}"
    content_hash = hashlib.sha256(tts["spoken_text"].encode("utf-8")).hexdigest()[:24]
    req_mode = (mode or "auto").lower()

    if req_mode in ("viseme", "viseme_bank", "audio_only"):
        return {
            "mode": "viseme_bank",
            "avatar_id": avatar_id,
            "voice_id": tts["voice_id"],
            "original_text": tts["original_text"],
            "spoken_text": tts["spoken_text"],
            "audio_url": tts["audio_url"],
            "duration_sec": tts["duration_sec"],
            "viseme_timeline": tts["viseme_timeline"],
            "rms_envelope": tts["rms_envelope"],
            "chunks": tts["chunks"],
            "viseme_manifest_url": f"/storage/avatars/{avatar_id}/viseme_bank/speaking_neutral/manifest.json",
            "video_url": None,
            "cached": tts["cached"],
        }

    av_ver_id = f"{avatar_id}_ver1"
    cache_key = build_cache_key(
        book_id=book_id,
        version_id=book_version_id,
        content_id=content_id,
        content_hash=content_hash,
        avatar_id=avatar_id,
        avatar_version=avatar_version,
        voice_id=tts["voice_id"],
        rate=rate,
        engine_version=CACHE_ENGINE_VERSION,
        render_profile="720p_25fps",
        language="vi-VN",
        access_scope=access_scope,
        is_personal=is_personal,
        owner_user_id=owner_user_id,
    )

    hit = lookup_cache(db, cache_key)
    if hit:
        return {
            "mode": "prerender",
            "avatar_id": avatar_id,
            "voice_id": tts["voice_id"],
            "original_text": tts["original_text"],
            "spoken_text": tts["spoken_text"],
            "audio_url": tts["audio_url"],
            "video_url": f"/api/v1/avatar/cache/{hit.id}/media",
            "subtitle_vtt_url": f"/api/v1/avatar/cache/{hit.id}/vtt" if hit.subtitle_vtt_url else None,
            "duration_sec": hit.duration_sec or tts["duration_sec"],
            "viseme_timeline": tts["viseme_timeline"],
            "chunks": tts["chunks"],
            "cache_id": hit.id,
            "cached": True,
        }

    py_exe, muse_root, prep_dir = resolve_musetalk_paths()
    can_musetalk = bool(py_exe and muse_root and prep_dir) and req_mode in ("prerender", "musetalk", "auto")
    if can_musetalk:
        out_mp4 = cache_storage_path(cache_key, is_personal=is_personal, owner_user_id=owner_user_id, ext=".mp4")
        out_vtt = out_mp4.with_suffix(".vtt")
        write_vtt_file(tts["chunks"], out_vtt)
        job_rec = AvatarRenderJob(
            id=str(uuid.uuid4()),
            avatar_version_id=av_ver_id,
            mode="prerender",
            status="running",
            text_hash=content_hash,
            input_text=tts["spoken_text"],
            priority=2 if not is_personal else 1,
            gpu_used=True,
            requested_by=owner_user_id,
        )
        db.add(job_rec)
        db.commit()
        try:
            with acquire_gpu_slot(db, job_type="avatar_short" if not is_personal else "avatar_live", target_id=content_id):
                report = run_musetalk_batch([{"audio_path": tts["wav_path"], "output_mp4": str(out_mp4)}])
            sync_stats = measure_av_sync(out_mp4)
            vram_peak = float((report.get("results") or [{}])[0].get("vram_peak_mb") or 0.0)
            job_rec.status = "completed"
            job_rec.progress_pct = 100
            job_rec.output_url = str(out_mp4)
            db.add(
                AvatarRenderOutput(
                    job_id=job_rec.id,
                    media_type="mp4_h264_aac",
                    file_url=str(out_mp4),
                    duration_sec=sync_stats.get("video_duration_sec") or tts["duration_sec"],
                    fps=25.0,
                    av_offset_ms=sync_stats.get("start_offset_ms") or 0.0,
                    subtitle_vtt_url=str(out_vtt),
                    file_size_bytes=out_mp4.stat().st_size if out_mp4.is_file() else 0,
                )
            )
            entry = store_cache_entry(
                db,
                cache_key=cache_key,
                book_id=book_id,
                book_version_id=book_version_id,
                content_id=content_id,
                content_hash=content_hash,
                avatar_version_id=av_ver_id,
                voice_id=tts["voice_id"],
                speech_rate=rate,
                lipsync_engine="musetalk_v15",
                render_profile="720p_25fps",
                language="vi-VN",
                access_scope=access_scope,
                is_personal=is_personal,
                owner_user_id=owner_user_id,
                media_path=out_mp4,
                audio_url=raw_audio_url,
                subtitle_vtt_path=out_vtt,
                alignment_json={"chunks": tts["chunks"]},
                duration_sec=sync_stats.get("video_duration_sec") or tts["duration_sec"],
            )
            return {
                "mode": "prerender",
                "avatar_id": avatar_id,
                "voice_id": tts["voice_id"],
                "original_text": tts["original_text"],
                "spoken_text": tts["spoken_text"],
                "audio_url": tts["audio_url"],
                "video_url": f"/api/v1/avatar/cache/{entry.id}/media",
                "subtitle_vtt_url": f"/api/v1/avatar/cache/{entry.id}/vtt",
                "duration_sec": entry.duration_sec,
                "viseme_timeline": tts["viseme_timeline"],
                "chunks": tts["chunks"],
                "av_sync_metrics": sync_stats,
                "vram_peak_mb": vram_peak,
                "render_report": report,
                "cache_id": entry.id,
                "cached": False,
            }
        except Exception as exc:
            job_rec.status = "failed"
            job_rec.error_message = str(exc)[:500]
            db.commit()

    return {
        "mode": "viseme_bank",
        "avatar_id": avatar_id,
        "voice_id": tts["voice_id"],
        "original_text": tts["original_text"],
        "spoken_text": tts["spoken_text"],
        "audio_url": tts["audio_url"],
        "duration_sec": tts["duration_sec"],
        "viseme_timeline": tts["viseme_timeline"],
        "rms_envelope": tts["rms_envelope"],
        "chunks": tts["chunks"],
        "viseme_manifest_url": f"/storage/avatars/{avatar_id}/viseme_bank/speaking_neutral/manifest.json",
        "video_url": None,
        "cached": tts["cached"],
    }


def generate_streaming_segments(
    db: Session,
    *,
    session: StreamSession,
    book_id: str | None = None,
    access_scope: str = "authenticated",
    original_text: str,
    avatar_id: str = DEFAULT_AVATAR_CODE,
    use_musetalk_chunks: bool = True,
    rate: float = 1.0,
) -> list[dict[str, Any]]:
    parts = split_semantic_chunks(original_text)
    segments: list[dict[str, Any]] = []
    for seq_idx, seg_text in enumerate(parts):
        if session.cancelled:
            break
        res = generate_avatar_speech_response(
            db,
            original_text=seg_text,
            mode="prerender" if (use_musetalk_chunks and seq_idx == 0) else "viseme_bank",
            avatar_id=avatar_id,
            content_id=f"stream:{session.session_id}:{seq_idx}",
            book_id=book_id,
            access_scope=access_scope,
            is_personal=True,
            owner_user_id=session.user_id,
            rate=rate,
        )
        segments.append({"seq": seq_idx, **res})
    return segments
