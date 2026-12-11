"""TLU AI Tutor Avatar Runtime Router — Hybrid MuseTalk + Piper Viseme Bank + GPU Scheduler."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
from typing import Any

import jwt
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import (
    EDITOR_ROLES,
    ensure_book_access,
    get_current_user_required,
    get_user_roles,
    has_system_admin_scope,
    has_scoped_book_role,
    require_roles,
)
from ..audio_tickets import verify_audio_ticket, valid_audio_filename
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
                return db.query(User).filter(User.id == str(payload["sub"]), User.is_active.is_(True)).first()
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
    text: str = Field(min_length=1, max_length=12000)
    mode: str = "viseme"
    avatar_id: str = DEFAULT_AVATAR_CODE
    book_id: str | None = None
    book_version_id: str | None = None
    content_id: str | None = None
    rate: float = Field(default=1.0, ge=0.70, le=1.30)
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
    book = None
    if body.book_id:
        book = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
        ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
        access_scope = book.access_scope or "authenticated"

    allow_shared = body.is_shared and (has_system_admin_scope(db, user, book) or (book is not None and has_scoped_book_role(db, user, roles, book)))
    ensure_default_avatar_seeded(db)
    res = generate_avatar_speech_response(
        db,
        original_text=body.text,
        mode=body.mode,
        avatar_id=body.avatar_id,
        book_id=book.id if book is not None else None,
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
    text: str = Field(min_length=1, max_length=12000)
    avatar_id: str = DEFAULT_AVATAR_CODE
    book_id: str | None = None
    use_musetalk_chunks: bool = True
    rate: float = Field(default=1.0, ge=0.70, le=1.30)


@router.post("/stream")
def stream_avatar_qa(
    body: AvatarStreamRequest,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    book = None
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
        book_id=book.id if book is not None else None,
        access_scope=book.access_scope if book is not None else "authenticated",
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
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
):
    cancelled = cancel_stream_session(session_id, owner_user_id=ctx[0].id)
    return {"session_id": session_id, "cancelled": cancelled}


@router.get("/tts/{filename}")
def serve_tts_audio(
    filename: str,
    ticket: str = Query(default=""),
    db: Session = Depends(get_db),
):
    if not valid_audio_filename(filename):
        raise HTTPException(status_code=400, detail="Tên tệp âm thanh không hợp lệ.")
    grant = verify_audio_ticket(settings.jwt_secret_key, filename, ticket)
    if not grant:
        raise HTTPException(status_code=401, detail="Liên kết âm thanh hết hạn hoặc không hợp lệ. Vui lòng phát lại.")
    user = db.query(User).filter(User.id == grant["u"], User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=401, detail="Tài khoản không hợp lệ.")
    if grant.get("b"):
        book = db.query(Book).filter(Book.id == grant["b"]).first()
        if not book:
            raise HTTPException(status_code=403, detail="Không còn quyền truy cập giáo trình.")
        ensure_book_access(book.access_scope, (user, get_user_roles(db, user.id)), db=db, book_obj=book)
    root = (settings.storage_path / "audio" / "_avatar_tts").resolve()
    target = (root / filename).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp âm thanh.")
    media_type = "audio/wav" if filename.endswith(".wav") else "audio/mpeg"
    return FileResponse(str(target), media_type=media_type, headers={"Cache-Control": "private, no-store", "Referrer-Policy": "no-referrer"})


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
    is_admin = has_system_admin_scope(db, user)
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
            if not has_system_admin_scope(db, req_user):
                raise HTTPException(status_code=403, detail="Nội dung cache thuộc phiên hỏi đáp riêng tư khác.")
    if row.book_id:
        bk = db.query(Book).filter((Book.id == row.book_id) | (Book.slug == row.book_id)).first()
        if not bk:
            raise HTTPException(status_code=403, detail="Giáo trình của video không còn tồn tại.")
        actor = (req_user, get_user_roles(db, req_user.id) if req_user else [])
        ensure_book_access(bk.access_scope, actor, db=db, book_obj=bk)
        ensure_book_access(row.access_scope or "authenticated", actor, db=db, book_obj=bk)
    elif (row.access_scope or "authenticated") != "public" and not req_user:
        raise HTTPException(status_code=401, detail="Cần đăng nhập để phát video bài giảng.")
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
