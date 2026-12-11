"""TLU AI Tutor Avatar Runtime Router — Hybrid MuseTalk + Piper Viseme Bank + GPU Scheduler."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
from typing import Any

import jwt
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..auth import (
    EDITOR_ROLES,
    ensure_book_access,
    get_current_user_required,
    get_user_roles,
    require_roles,
)
from ..config import settings
from ..database import get_db
from ..models import Avatar, AvatarMediaCache, AvatarStateAsset, AvatarVersion, Book, User
from services.avatar_runtime.avatar_cache import delete_cache_entry, get_cache_summary
from services.avatar_runtime.avatar_preparation import verify_and_record_preparation
from services.avatar_runtime.avatar_registry import (
    DEFAULT_AVATAR_CODE,
    REQUIRED_STATES,
    avatar_root_dir,
    ensure_default_avatar_seeded,
    inspect_avatar_folder,
    probe_video_file,
    write_inventory_json,
)
from services.avatar_runtime.job_manager import get_scheduler_snapshot
from services.avatar_runtime.lipsync_provider import (
    generate_avatar_speech_response,
    generate_streaming_segments,
)
from services.avatar_runtime.pronunciation import load_pronunciation_dictionary
from services.avatar_runtime.runtime_health import collect_runtime_health
from services.avatar_runtime.streaming_manager import cancel_stream_session, create_stream_session

router = APIRouter(prefix="/avatar", tags=["avatar"])


def _resolve_user_for_media(access_token: str | None, user: User | None, db: Session) -> User | None:
    if user is not None:
        return user
    if access_token:
        try:
            payload = jwt.decode(access_token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
            if payload and payload.get("sub"):
                return db.query(User).filter(User.id == str(payload["sub"])).first()
        except jwt.PyJWTError:
            return None
    return None


@router.get("/health")
def avatar_runtime_health(
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    _, roles = ctx
    health = collect_runtime_health()
    if any(r in ("system_admin", "lecturer", "producer", "editor", "reviewer", "author") for r in roles):
        health["gpu_scheduler"] = get_scheduler_snapshot(db)
    return health


@router.get("/list")
def list_registered_avatars(db: Session = Depends(get_db)):
    inv = ensure_default_avatar_seeded(db)
    avatars = db.query(Avatar).filter(Avatar.status == "active").all()
    items = []
    for av in avatars:
        vers = db.query(AvatarVersion).filter(AvatarVersion.avatar_id == av.id).all()
        v_obj = vers[0] if vers else None
        states = {}
        if v_obj:
            for st in db.query(AvatarStateAsset).filter(AvatarStateAsset.avatar_version_id == v_obj.id).all():
                states[st.state_name] = {
                    "url": st.video_url,
                    "duration_sec": st.duration_sec,
                    "width": (st.metadata_json or {}).get("width", 1280),
                    "height": (st.metadata_json or {}).get("height", 720),
                }
        items.append(
            {
                "id": av.id,
                "display_name": av.name,
                "origin_label": av.origin_type,
                "description": av.role_title,
                "portrait_url": av.preview_image_url,
                "is_default": av.is_default,
                "version_id": v_obj.id if v_obj else None,
                "version_tag": v_obj.version_tag if v_obj else None,
                "viseme_manifest_url": f"/storage/avatars/{av.slug}/viseme_bank/speaking_neutral/manifest.json",
                "states": states,
                "is_ready": inv["is_ready"] if av.id == DEFAULT_AVATAR_CODE else bool(states.get("idle")),
                "missing_states": inv["missing_states"] if av.id == DEFAULT_AVATAR_CODE else [],
            }
        )
    return {"items": items}


@router.get("/preparation")
def check_avatar_preparation(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "lecturer", "producer", "editor")),
    db: Session = Depends(get_db),
):
    return verify_and_record_preparation(db, DEFAULT_AVATAR_CODE)


@router.get("/pronunciation-dictionary")
def get_pronunciation_dictionary():
    return load_pronunciation_dictionary()


class AvatarSpeakRequest(BaseModel):
    text: str
    mode: str = "viseme"
    avatar_id: str = DEFAULT_AVATAR_CODE
    book_id: str | None = None
    book_version_id: str | None = None
    content_id: str | None = None
    rate: float = 1.0
    printed_page: int | None = None
    prefer_edge: bool = False
    is_shared: bool = False


@router.post("/speak")
def speak_with_avatar(
    body: AvatarSpeakRequest,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="Nội dung văn bản cần đọc không được để trống.")
    access_scope = "authenticated"
    if body.book_id:
        book = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
        ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
        access_scope = book.access_scope or "authenticated"

    allow_shared = body.is_shared and any(r in ("system_admin", *EDITOR_ROLES) for r in roles)
    ensure_default_avatar_seeded(db)
    res = generate_avatar_speech_response(
        db,
        original_text=body.text,
        mode=body.mode,
        avatar_id=body.avatar_id,
        book_id=body.book_id,
        book_version_id=body.book_version_id,
        content_id=body.content_id,
        access_scope=access_scope,
        is_personal=not allow_shared,
        owner_user_id=user.id,
        rate=body.rate,
        printed_page=body.printed_page,
        prefer_edge=body.prefer_edge,
    )
    return res


class AvatarStreamRequest(BaseModel):
    text: str
    avatar_id: str = DEFAULT_AVATAR_CODE
    book_id: str | None = None
    use_musetalk_chunks: bool = True
    rate: float = 1.0


@router.post("/stream")
def stream_avatar_qa(
    body: AvatarStreamRequest,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    if body.book_id:
        book = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
        ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="Nội dung trả lời trống.")
    sess = create_stream_session(user.id)
    segments = generate_streaming_segments(
        db,
        session=sess,
        original_text=body.text,
        avatar_id=body.avatar_id,
        use_musetalk_chunks=body.use_musetalk_chunks,
        rate=body.rate,
    )
    return {
        "session_id": sess.session_id,
        "cancelled": sess.cancelled,
        "segments": segments,
    }


@router.post("/stream/{session_id}/cancel")
def cancel_avatar_stream(
    session_id: str,
    _ctx: tuple[User, list[str]] = Depends(get_current_user_required),
):
    cancelled = cancel_stream_session(session_id)
    return {"session_id": session_id, "cancelled": cancelled}


@router.get("/tts/{filename}")
def serve_tts_audio(
    filename: str,
    access_token: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    # Strictly lock filename inside _avatar_tts to prevent path traversal
    safe_name = Path(filename).name
    if safe_name != filename or not (safe_name.endswith(".wav") or safe_name.endswith(".mp3")):
        raise HTTPException(status_code=400, detail="Tên tệp âm thanh không hợp lệ.")
    target = settings.storage_path / "audio" / "_avatar_tts" / safe_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp âm thanh.")
    _ = access_token
    media_type = "audio/wav" if safe_name.endswith(".wav") else "audio/mpeg"
    return FileResponse(str(target), media_type=media_type)


@router.get("/cache/summary")
def avatar_cache_summary(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "lecturer", "producer")),
    db: Session = Depends(get_db),
):
    return get_cache_summary(db)


@router.delete("/cache/{entry_id}")
def remove_avatar_cache_entry(
    entry_id: str,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    row = db.query(AvatarMediaCache).filter(AvatarMediaCache.id == entry_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Không tìm thấy mục cache.")
    is_admin = "system_admin" in roles or any(r in EDITOR_ROLES for r in roles)
    if not is_admin and row.owner_user_id != user.id:
        raise HTTPException(status_code=403, detail="Không có quyền xóa cache của người dùng khác.")
    delete_cache_entry(db, entry_id)
    return {"deleted": True, "id": entry_id}


def _authorized_cache_row(entry_id: str, access_token: str | None, db: Session) -> AvatarMediaCache:
    row = db.query(AvatarMediaCache).filter(AvatarMediaCache.id == entry_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Không tìm thấy học liệu avatar trong cache.")
    req_user = _resolve_user_for_media(access_token, None, db)
    if row.is_personal:
        if not req_user:
            raise HTTPException(status_code=401, detail="Cần đăng nhập để mở nội dung hỏi đáp cá nhân.")
        if req_user.id != row.owner_user_id:
            role_names = get_user_roles(db, req_user.id)
            if "system_admin" not in role_names:
                raise HTTPException(status_code=403, detail="Nội dung cache thuộc phiên hỏi đáp riêng tư khác.")
    elif row.book_id and row.access_scope != "public":
        if not req_user:
            raise HTTPException(status_code=401, detail="Cần đăng nhập để phát video bài giảng.")
        role_names = get_user_roles(db, req_user.id)
        bk = db.query(Book).filter((Book.id == row.book_id) | (Book.slug == row.book_id)).first()
        if bk:
            ensure_book_access(bk.access_scope, (req_user, role_names), db=db, book_obj=bk)
    return row


@router.get("/cache/{entry_id}/media")
def serve_cached_avatar_video(
    entry_id: str,
    access_token: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    row = _authorized_cache_row(entry_id, access_token, db)
    p = Path(row.video_url or "")
    if not row.video_url or not p.is_file():
        raise HTTPException(status_code=404, detail="Tệp video trong cache không còn trên ổ đĩa.")
    return FileResponse(str(p), media_type="video/mp4")


@router.get("/cache/{entry_id}/vtt")
def serve_cached_avatar_vtt(
    entry_id: str,
    access_token: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    row = _authorized_cache_row(entry_id, access_token, db)
    if not row.subtitle_vtt_url or not Path(row.subtitle_vtt_url).is_file():
        raise HTTPException(status_code=404, detail="Không có tệp phụ đề VTT.")
    return FileResponse(str(row.subtitle_vtt_url), media_type="text/vtt")


@router.post("/upload-state")
async def upload_avatar_flow_state(
    state_name: str = Form(...),
    avatar_id: str = Form(DEFAULT_AVATAR_CODE),
    file: UploadFile = File(...),
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
    db: Session = Depends(get_db),
):
    clean_state = state_name.strip().lower()
    if clean_state not in REQUIRED_STATES:
        raise HTTPException(status_code=400, detail=f"Trạng thái phải thuộc: {', '.join(REQUIRED_STATES)}")
    safe_avatar = Path(avatar_id).name
    if not safe_avatar:
        raise HTTPException(status_code=400, detail="Mã avatar không hợp lệ.")
    if not (file.filename or "").lower().endswith(".mp4"):
        raise HTTPException(status_code=400, detail="Chỉ chấp nhận video nguồn Google Flow định dạng .mp4")

    dest_dir = avatar_root_dir(safe_avatar) / "states"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{clean_state}.mp4"
    tmp = dest.with_suffix(".mp4.tmp")
    with tmp.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    os.replace(tmp, dest)

    meta = probe_video_file(dest)
    ensure_default_avatar_seeded(db)
    write_inventory_json(safe_avatar)
    return {"uploaded": True, "state_name": clean_state, "avatar_id": safe_avatar, **meta}
