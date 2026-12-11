"""Authorization gate for /storage/* media files, preserving StaticFiles Range 206 streaming."""
from __future__ import annotations

from pathlib import Path, PurePosixPath
from urllib.parse import unquote

import jwt
from fastapi import HTTPException, Request, status
from sqlalchemy import String, cast, or_
from sqlalchemy.orm import Session

from .auth import ensure_book_access, get_user_roles, has_scoped_book_role, has_system_admin_scope
from .config import settings
from .models import (
    AssetLibraryItem,
    Avatar,
    AvatarMediaCache,
    Book,
    LessonSegment,
    LessonVersion,
    Resource,
    ResourceLink,
    BookVersion,
    Simulation,
    SmartLesson,
    User,
)

FORBIDDEN_STATIC_AREAS = {"originals", "pdf", "packages", "exports", "audio", "voices"}
PUBLIC_IMAGE_PREFIXES = ("cover", "tlu_logo", "logo")


def extract_request_actor(request: Request, db: Session) -> tuple[User | None, list[str]]:
    """Decode optional Bearer header or ?access_token= JWT for media requests."""
    token = request.query_params.get("access_token")
    auth_header = request.headers.get("authorization", "")
    if not token and auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()
    if not token:
        return None, []
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Phiên đăng nhập không hợp lệ.") from exc
    user_id = str(payload.get("sub") or "")
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tài khoản không tồn tại hoặc đã bị khóa.")
    return user, get_user_roles(db, user.id)


def _authorize_resource_rows(
    rows: list[Resource],
    ctx: tuple[User | None, list[str]],
    db: Session,
) -> None:
    user, roles = ctx
    for res in rows:
        bk_ids: list[str] = [res.book_id] if res.book_id else []
        for lk, bid in (
            db.query(ResourceLink, BookVersion.book_id)
            .join(BookVersion, ResourceLink.book_version_id == BookVersion.id)
            .filter(ResourceLink.resource_id == res.id)
            .all()
        ):
            if bid:
                bk_ids.append(bid)
        linked_books = db.query(Book).filter(Book.id.in_(list(set(bk_ids)))).all() if bk_ids else []
        is_scoped_ed = has_system_admin_scope(db, user) or any(
            has_scoped_book_role(db, user, roles, bk) for bk in linked_books
        )
        if res.status not in {"approved", "published"}:
            if user is None:
                raise HTTPException(status_code=401, detail="Tài nguyên chưa phát hành yêu cầu đăng nhập.")
            if not is_scoped_ed and res.created_by != user.id:
                raise HTTPException(status_code=403, detail="Tài nguyên đang chờ kiểm duyệt.")

        eff_scope = getattr(res, "access_scope", None) or "authenticated"
        strict_book = next((bk for bk in linked_books if bk.access_scope in {"course", "restricted"}), None)
        if strict_book is not None:
            ensure_book_access(strict_book.access_scope, ctx, db=db, book_obj=strict_book)
        elif eff_scope != "public":
            if user is None:
                raise HTTPException(status_code=401, detail="Tài nguyên học liệu yêu cầu đăng nhập.")
            if linked_books:
                # Allow if user has access to at least one linked book under eff_scope
                allowed = False
                for bk in linked_books:
                    try:
                        ensure_book_access(eff_scope, ctx, db=db, book_obj=bk)
                        allowed = True
                        break
                    except HTTPException:
                        continue
                if not allowed:
                    raise HTTPException(status_code=403, detail="Không có quyền mở tài nguyên thuộc giáo trình này.")
            elif not is_scoped_ed and eff_scope != "authenticated":
                raise HTTPException(status_code=403, detail="Tài nguyên giới hạn quyền truy cập.")


def _authorize_simulation(
    sim: Simulation,
    ctx: tuple[User | None, list[str]],
    db: Session,
) -> None:
    user, roles = ctx
    bk = db.query(Book).filter(Book.id == sim.book_id).first() if sim.book_id else None
    is_scoped_ed = has_system_admin_scope(db, user, bk) or (
        bk is not None and has_scoped_book_role(db, user, roles, bk)
    )
    if sim.status not in {"approved", "published"}:
        if user is None:
            raise HTTPException(status_code=401, detail="Mô phỏng chưa xuất bản yêu cầu đăng nhập biên tập.")
        if not is_scoped_ed:
            raise HTTPException(status_code=403, detail="Mô phỏng chưa được kiểm duyệt để truy cập.")

    sim_scope = getattr(sim, "access_scope", None) or "authenticated"
    eff_scope = bk.access_scope if (bk is not None and bk.access_scope in {"course", "restricted"}) else sim_scope
    if eff_scope == "public":
        return
    if user is None:
        raise HTTPException(status_code=401, detail="Tài nguyên mô phỏng yêu cầu đăng nhập.")
    if is_scoped_ed:
        return
    if bk is not None:
        ensure_book_access(eff_scope, ctx, db=db, book_obj=bk)
    elif eff_scope != "authenticated":
        raise HTTPException(status_code=403, detail="Mô phỏng này giới hạn quyền truy cập.")


def authorize_storage_request(request: Request, db: Session) -> None:
    """Enforce zero-trust media authorization for all /storage/* subtrees."""
    clean_path = unquote(request.url.path)
    posix_parts = [p for p in PurePosixPath(clean_path).parts if p not in ("/", "")]
    if len(posix_parts) < 3 or posix_parts[0] != "storage":
        raise HTTPException(status_code=404, detail="Đường dẫn tài nguyên không hợp lệ.")
    if any(p in {".", ".."} or "\\" in p for p in posix_parts):
        raise HTTPException(status_code=403, detail="Đường dẫn truy cập không hợp lệ.")

    area = posix_parts[1]
    rel_parts = posix_parts[2:]
    rel_path = "/".join(rel_parts)
    req_url = f"/storage/{area}/{rel_path}"

    # Verify canonical disk target never escapes storage root
    storage_root = settings.storage_path.resolve()
    disk_target = (storage_root / area / rel_path).resolve()
    if not disk_target.is_relative_to(storage_root):
        raise HTTPException(status_code=403, detail="Truy cập tệp ngoài vùng cho phép bị từ chối.")

    if area in FORBIDDEN_STATIC_AREAS:
        raise HTTPException(status_code=403, detail="Thư mục nguồn và PDF gốc không phục vụ trực tiếp qua /storage.")

    ctx = extract_request_actor(request, db)
    user, roles = ctx

    if area == "images":
        fname = disk_target.name.lower()
        if fname.startswith(PUBLIC_IMAGE_PREFIXES):
            return
        if user is None:
            raise HTTPException(status_code=401, detail="Hình ảnh giáo trình yêu cầu đăng nhập.")
        folder = rel_parts[0] if len(rel_parts) > 1 else ""
        if folder:
            bk = db.query(Book).filter(or_(Book.slug == folder, Book.id == folder, Book.domain == folder)).first()
            if bk is not None:
                ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
        return

    if area == "avatars":
        av_slug = rel_parts[0]
        if len(rel_parts) >= 2 and (
            rel_parts[1] in {"states", "viseme_bank", "avatar_portrait.png", "inventory.json"}
        ):
            if db.query(Avatar.id).filter(Avatar.slug == av_slug).first() or av_slug == "tlu_nu_sinh_v1":
                return
        if user is None:
            raise HTTPException(status_code=401, detail="Tệp avatar yêu cầu đăng nhập.")
        if not has_system_admin_scope(db, user):
            raise HTTPException(status_code=403, detail="Không có quyền truy cập tệp nội bộ avatar.")
        return

    if area == "avatar_cache":
        if user is None:
            raise HTTPException(status_code=401, detail="Video cache trợ giảng yêu cầu đăng nhập.")
        fname = Path(rel_path).name
        row = (
            db.query(AvatarMediaCache)
            .filter(
                or_(
                    AvatarMediaCache.video_url == req_url,
                    AvatarMediaCache.subtitle_vtt_url == req_url,
                    AvatarMediaCache.video_url.endswith(f"/{fname}"),
                    AvatarMediaCache.subtitle_vtt_url.endswith(f"/{fname}"),
                )
            )
            .first()
        )
        if not row:
            if not has_system_admin_scope(db, user):
                raise HTTPException(status_code=403, detail="Tệp avatar cache chưa đăng ký quyền truy cập.")
            return
        if row.is_personal:
            if row.owner_user_id != user.id and not has_system_admin_scope(db, user):
                raise HTTPException(status_code=403, detail="Video cache thuộc phiên hỏi đáp riêng tư khác.")
            return
        if row.book_id:
            bk = db.query(Book).filter((Book.id == row.book_id) | (Book.slug == row.book_id)).first()
            if bk:
                ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
                ensure_book_access(row.access_scope or "authenticated", ctx, db=db, book_obj=bk)
                return
            raise HTTPException(status_code=403, detail="Giáo trình của video không còn tồn tại.")
        if (row.access_scope or "authenticated") != "public" and not user:
            raise HTTPException(status_code=401, detail="Yêu cầu đăng nhập.")
        return

    if area == "assets":
        top = rel_parts[0]
        asset = db.query(AssetLibraryItem).filter(
            or_(
                AssetLibraryItem.glb_path == req_url,
                AssetLibraryItem.thumbnail_path == req_url,
                AssetLibraryItem.code == top,
            )
        ).first()
        if asset:
            return
        if user is None:
            raise HTTPException(status_code=401, detail="Tệp tài nguyên chưa công khai.")
        return

    if area == "figure_models":
        top = rel_parts[0]
        res_rows = db.query(Resource).filter(
            or_(
                Resource.media_url.contains(f"/storage/figure_models/{top}"),
                cast(Resource.body_json, String).contains(f"/storage/figure_models/{top}"),
            )
        ).all()
        if res_rows:
            _authorize_resource_rows(res_rows, ctx, db)
            return
        if db.query(AssetLibraryItem.id).filter(AssetLibraryItem.code == top).first():
            return
        if user is None:
            raise HTTPException(status_code=401, detail="Mô hình hình vẽ yêu cầu đăng nhập.")
        if not has_system_admin_scope(db, user):
            raise HTTPException(status_code=403, detail="Không có quyền truy cập mô hình chưa phát hành.")
        return

    if area in {"models", "videos", "previews"}:
        stem = Path(rel_parts[-1]).stem
        base_stem = stem.removesuffix("_lecture").removesuffix("_sheet")
        sim_filters = [
            Simulation.glb_url == req_url,
            Simulation.video_url == req_url,
            Simulation.captions_vtt_url == req_url,
            Simulation.thumbnail_url == req_url,
        ]
        if area == "models":
            sim_filters.append(Simulation.glb_url.like(f"%/models/{rel_parts[0]}/%"))
        elif area == "videos":
            sim_filters.append(Simulation.video_url == f"/storage/videos/{base_stem}.mp4")
        elif area == "previews":
            sim_filters.append(Simulation.video_url == f"/storage/videos/{base_stem}.mp4")

        sim = db.query(Simulation).filter(or_(*sim_filters)).first()
        if sim:
            _authorize_simulation(sim, ctx, db)
            return

        # Also check Smart Classroom segments or Resources referencing this media URL
        seg = db.query(LessonSegment).filter(LessonSegment.avatar_video_url == req_url).first()
        if seg:
            lv = db.query(LessonVersion).filter(LessonVersion.id == seg.lesson_version_id).first()
            lsn = db.query(SmartLesson).filter(SmartLesson.id == lv.lesson_id).first() if lv else None
            bk = db.query(Book).filter(Book.id == lsn.book_id).first() if (lsn and lsn.book_id) else None
            if lsn and lsn.review_status not in {"approved", "published"}:
                if user is None:
                    raise HTTPException(status_code=401, detail="Bài giảng chưa phát hành yêu cầu đăng nhập.")
                if not (has_system_admin_scope(db, user, bk) or (bk and has_scoped_book_role(db, user, roles, bk))):
                    raise HTTPException(status_code=403, detail="Bài giảng chưa xuất bản.")
            if bk:
                ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
            return

        res_rows = db.query(Resource).filter(
            or_(Resource.media_url == req_url, cast(Resource.body_json, String).contains(req_url))
        ).all()
        if res_rows:
            _authorize_resource_rows(res_rows, ctx, db)
            return

        if user is None:
            raise HTTPException(status_code=401, detail="Tệp media này yêu cầu đăng nhập hoặc chưa được công khai.")
        if not has_system_admin_scope(db, user):
            raise HTTPException(status_code=403, detail="Không có quyền truy cập tệp media chưa gắn quyền công khai.")
        return

    if user is None:
        raise HTTPException(status_code=401, detail="Truy cập tài nguyên lưu trữ yêu cầu đăng nhập.")
