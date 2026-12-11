"""12-Key Avatar Media Cache — isolates shared textbook renders vs personal Q&A renders."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.config import settings
from services.api.app.models import AvatarMediaCache

CACHE_ENGINE_VERSION = "musetalk-v1.5-piper"


def build_cache_key(
    *,
    book_id: str | None,
    version_id: str | None,
    content_id: str | None,
    content_hash: str,
    avatar_id: str,
    avatar_version: str,
    voice_id: str,
    rate: float,
    engine_version: str = CACHE_ENGINE_VERSION,
    render_profile: str = "720p_25fps",
    language: str = "vi-VN",
    access_scope: str = "authenticated",
    is_personal: bool = False,
    owner_user_id: str | None = None,
) -> str:
    """Compute SHA-256 deterministic key across all 12 spec dimensions (+ owner when personal)."""
    parts = [
        book_id or "_",
        version_id or "_",
        content_id or "_",
        content_hash,
        avatar_id,
        avatar_version,
        voice_id,
        f"{float(rate):.2f}",
        engine_version,
        render_profile,
        language,
        access_scope,
        f"personal:{owner_user_id or '_'}" if is_personal else "shared",
    ]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:32]


def cache_storage_path(cache_key: str, *, is_personal: bool, owner_user_id: str | None = None, ext: str = ".mp4") -> Path:
    base = settings.storage_path / "avatar_cache"
    if is_personal:
        safe_owner = (owner_user_id or "anon").replace("/", "_")
        folder = base / "personal" / safe_owner
    else:
        folder = base / "shared"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"{cache_key}{ext}"


def lookup_cache(db: Session, cache_key: str) -> AvatarMediaCache | None:
    row = db.query(AvatarMediaCache).filter(AvatarMediaCache.cache_key == cache_key).first()
    if not row or not row.video_url:
        return None
    if not Path(row.video_url).is_file():
        return None
    row.last_accessed_at = datetime.now(timezone.utc)
    db.commit()
    return row


def store_cache_entry(
    db: Session,
    *,
    cache_key: str,
    book_id: str | None,
    book_version_id: str | None,
    content_id: str | None,
    content_hash: str,
    avatar_version_id: str,
    voice_id: str,
    speech_rate: float,
    lipsync_engine: str,
    render_profile: str,
    language: str,
    access_scope: str,
    is_personal: bool,
    owner_user_id: str | None,
    media_path: Path,
    audio_url: str | None = None,
    subtitle_vtt_path: Path | None = None,
    alignment_json: dict[str, Any] | None = None,
    duration_sec: float = 0.0,
) -> AvatarMediaCache:
    size_bytes = media_path.stat().st_size if media_path.is_file() else 0
    row = db.query(AvatarMediaCache).filter(AvatarMediaCache.cache_key == cache_key).first()
    if row:
        row.video_url = str(media_path)
        row.audio_url = audio_url
        row.subtitle_vtt_url = str(subtitle_vtt_path) if subtitle_vtt_path else None
        row.alignment_json = alignment_json or {}
        row.size_bytes = size_bytes
        row.duration_sec = duration_sec
        row.last_accessed_at = datetime.now(timezone.utc)
    else:
        row = AvatarMediaCache(
            cache_key=cache_key,
            book_id=book_id,
            book_version_id=book_version_id,
            content_id=content_id,
            content_hash=content_hash,
            avatar_version_id=avatar_version_id,
            voice_id=voice_id,
            speech_rate=speech_rate,
            lipsync_engine=lipsync_engine,
            render_profile=render_profile,
            language=language,
            access_scope=access_scope,
            is_personal=is_personal,
            owner_user_id=owner_user_id,
            video_url=str(media_path),
            audio_url=audio_url,
            subtitle_vtt_url=str(subtitle_vtt_path) if subtitle_vtt_path else None,
            alignment_json=alignment_json or {},
            size_bytes=size_bytes,
            duration_sec=duration_sec,
        )
        db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_cache_summary(db: Session) -> dict[str, Any]:
    rows = db.query(AvatarMediaCache).order_by(AvatarMediaCache.last_accessed_at.desc()).all()
    shared = [r for r in rows if not r.is_personal]
    personal = [r for r in rows if r.is_personal]
    return {
        "total_entries": len(rows),
        "shared_entries": len(shared),
        "personal_entries": len(personal),
        "total_size_mb": round(sum(r.size_bytes for r in rows) / (1024 * 1024), 2),
        "items": [
            {
                "id": r.id,
                "cache_key": r.cache_key,
                "book_id": r.book_id,
                "content_id": r.content_id,
                "avatar_version_id": r.avatar_version_id,
                "lipsync_engine": r.lipsync_engine,
                "is_personal": r.is_personal,
                "access_scope": r.access_scope,
                "duration_sec": r.duration_sec,
                "size_mb": round(r.size_bytes / (1024 * 1024), 2),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows[:60]
        ],
    }


def delete_cache_entry(db: Session, entry_id: str) -> bool:
    row = db.query(AvatarMediaCache).filter(AvatarMediaCache.id == entry_id).first()
    if not row:
        return False
    for fp in (row.video_url, row.subtitle_vtt_url):
        if fp and Path(fp).is_file():
            try:
                Path(fp).unlink()
            except Exception:
                pass
    db.delete(row)
    db.commit()
    return True


def invalidate_version_cache(db: Session, book_version_id: str) -> int:
    rows = db.query(AvatarMediaCache).filter(AvatarMediaCache.book_version_id == book_version_id).all()
    count = 0
    for r in rows:
        if delete_cache_entry(db, r.id):
            count += 1
    return count
