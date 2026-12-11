"""Playback Manifest Builder — single master clock tying Avatar, Subtitle, and Timeline events."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from services.api.app.models import MediaSyncManifest


def build_and_store_sync_manifest(
    db: Session,
    *,
    target_type: str,
    target_id: str,
    audio_url: str | None,
    video_url: str | None,
    vtt_url: str | None,
    duration_sec: float,
    measured_av_offset_ms: float | None = None,
    chunks: list[dict[str, Any]] | None = None,
    viseme_timeline: list[dict[str, Any]] | None = None,
    events: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    manifest = {
        "master_clock": "audio_primary",
        "target_type": target_type,
        "target_id": target_id,
        "audio_url": audio_url,
        "video_url": video_url,
        "vtt_url": vtt_url,
        "duration_sec": duration_sec,
        "subtitle_cues": chunks or [],
        "viseme_timeline": viseme_timeline or [],
        "synchronized_events": events or [],
    }
    rec = (
        db.query(MediaSyncManifest)
        .filter(MediaSyncManifest.target_type == target_type, MediaSyncManifest.target_id == target_id)
        .first()
    )
    if not rec:
        rec = MediaSyncManifest(
            target_type=target_type,
            target_id=target_id,
            audio_clock_ms=round(duration_sec * 1000.0, 2),
            video_fps=25.0,
            measured_av_offset_ms=measured_av_offset_ms,
            manifest_json=manifest,
        )
        db.add(rec)
    else:
        rec.audio_clock_ms = round(duration_sec * 1000.0, 2)
        rec.measured_av_offset_ms = measured_av_offset_ms
        rec.manifest_json = manifest
    db.commit()
    return manifest
