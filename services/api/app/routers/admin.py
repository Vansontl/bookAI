"""SmartBook Admin Center: dashboard, users/roles, access control, audit logs, Excel exports."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import has_system_admin_scope, require_book_editor, require_roles
from ..calculations import list_calculation_modules
from ..config import ROOT_DIR, settings
from ..database import engine, get_db
from ..exporters import export_review_workbook
from ..models import (
    AuditLog,
    Book,
    Chapter,
    Hotspot,
    PracticeQuestion,
    RenderJob,
    Resource,
    ReviewQuestion,
    Role,
    RoleAssignment,
    Simulation,
    User,
)


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard")
def admin_dashboard(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "unit_admin", "lecturer", "reviewer")),
    db: Session = Depends(get_db),
):
    published_books = db.query(func.count(Book.id)).filter(Book.status == "published").scalar() or 0
    total_books = db.query(func.count(Book.id)).scalar() or 0
    pending_hotspots = db.query(func.count(Hotspot.id)).filter(Hotspot.status == "pending_review").scalar() or 0
    pending_resources = db.query(func.count(Resource.id)).filter(Resource.status == "pending_review").scalar() or 0
    failed_jobs = db.query(func.count(RenderJob.id)).filter(RenderJob.status == "failed").scalar() or 0
    total_users = db.query(func.count(User.id)).scalar() or 0

    storage_bytes = 0
    if settings.storage_path.exists():
        for p in settings.storage_path.rglob("*"):
            if p.is_file():
                storage_bytes += p.stat().st_size

    return {
        "published_books": published_books,
        "total_books": total_books,
        "pending_review_count": pending_hotspots + pending_resources,
        "failed_render_jobs": failed_jobs,
        "total_users": total_users,
        "storage_used_mb": round(storage_bytes / (1024 * 1024), 2),
    }


@router.get("/users")
def list_users(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.asc()).all()
    out = []
    for u in users:
        role_names = [ra.role.name for ra in u.roles if ra.role]
        out.append({"id": u.id, "email": u.email, "full_name": u.full_name, "is_active": u.is_active, "roles": role_names})
    return {"items": out}


class AssignRoleBody(BaseModel):
    role_name: str
    scope_type: str = "global"  # global | organization | academic_unit | department | course | book
    scope_id: str = "global"


@router.post("/users/{user_id}/roles")
def assign_role(
    user_id: str,
    body: AssignRoleBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
    db: Session = Depends(get_db),
):
    actor, _ = ctx
    if not has_system_admin_scope(db, actor):
        raise HTTPException(status_code=403, detail="Yêu cầu quyền system_admin hợp lệ.")
    if body.scope_type not in {"global", "organization", "academic_unit", "department", "course", "book"}:
        raise HTTPException(status_code=400, detail="scope_type phân quyền không hợp lệ.")
    u = db.query(User).filter(User.id == user_id).first()
    r = db.query(Role).filter(Role.name == body.role_name).first()
    if not u or not r:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng hoặc vai trò.")
    exists = (
        db.query(RoleAssignment)
        .filter(
            RoleAssignment.user_id == u.id,
            RoleAssignment.role_id == r.id,
            RoleAssignment.scope_type == body.scope_type,
            RoleAssignment.scope_id == body.scope_id,
        )
        .first()
    )
    if not exists:
        db.add(RoleAssignment(user_id=u.id, role_id=r.id, scope_type=body.scope_type, scope_id=body.scope_id))
        db.add(AuditLog(
            actor_user_id=actor.id,
            action="assign_role",
            entity_type="user",
            entity_id=u.id,
            details_json={"role": r.name, "scope_type": body.scope_type, "scope_id": body.scope_id},
        ))
        db.commit()
    return {"user_id": u.id, "role": r.name, "scope_type": body.scope_type, "scope_id": body.scope_id}


class UpdateBookAccessBody(BaseModel):
    access_scope: str  # public | authenticated | course | restricted
    status: str | None = None


@router.patch("/books/{book_id}/access")
def update_book_access(
    book_id: str,
    body: UpdateBookAccessBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    if body.access_scope not in {"public", "authenticated", "course", "restricted"}:
        raise HTTPException(status_code=400, detail="Phạm vi truy cập không hợp lệ.")
    b = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not b:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    actor = require_book_editor(db, ctx, b, allowed_roles=("system_admin", "unit_admin"))
    b.access_scope = body.access_scope
    if body.status:
        b.status = body.status
    db.add(AuditLog(actor_user_id=actor.id, action="update_book_access", entity_type="book", entity_id=b.id, details_json=body.model_dump()))
    db.commit()
    return {"id": b.id, "access_scope": b.access_scope, "status": b.status}


@router.get("/audit-logs")
def list_audit_logs(
    limit: int = 50,
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return {
        "items": [
            {
                "id": l.id,
                "actor_user_id": l.actor_user_id,
                "action": l.action,
                "entity_type": l.entity_type,
                "entity_id": l.entity_id,
                "details": l.details_json,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    }


@router.get("/export-review-workbook.xlsx")
def export_expert_review_excel(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "lecturer", "reviewer", "author")),
    db: Session = Depends(get_db),
):
    hotspots = [
        {"id": h.id, "pdf_page_index": h.pdf_page_index, "printed_page_number": h.printed_page_number, "hotspot_type": h.hotspot_type, "anchor_text": h.anchor_text, "source_ref": h.source_ref, "status": h.status}
        for h in db.query(Hotspot).all()
    ]
    sims = [
        {"slug": s.slug, "title": s.title, "chapter_number": s.chapter_number, "level_badge": s.level_badge, "steps_json": s.steps_json, "status": s.status}
        for s in db.query(Simulation).all()
    ]
    rqs = [
        {"chapter_number": ch.chapter_number, "order_in_chapter": rq.order_in_chapter, "pdf_page_index": rq.pdf_page_index, "printed_page_number": rq.printed_page_number, "question_text": rq.question_text, "review_status": rq.review_status}
        for rq, ch in db.query(ReviewQuestion, Chapter).join(Chapter, ReviewQuestion.chapter_id == Chapter.id).all()
    ]
    pqs = [
        {"id": p.id, "chapter_number": p.chapter_number, "question_type": p.question_type, "prompt": p.prompt, "source_ref": p.source_ref, "is_ai_generated": p.is_ai_generated, "status": p.status}
        for p in db.query(PracticeQuestion).all()
    ]
    out_path = settings.storage_path / "exports" / "expert_review_workbook.xlsx"
    export_review_workbook(out_path, hotspots, sims, list_calculation_modules(), rqs, pqs)
    return FileResponse(str(out_path), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename="TLU_SmartBook_Expert_Review.xlsx")


@router.get("/backups")
def list_backups(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
):
    bdir = ROOT_DIR / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    files = sorted(bdir.glob("*.sqlite"), key=lambda p: p.stat().st_mtime, reverse=True)
    return {
        "items": [
            {
                "filename": f.name,
                "size_bytes": f.stat().st_size,
                "created_at": datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).isoformat(),
            }
            for f in files
        ]
    }


@router.post("/backup")
def create_db_backup(
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
    db: Session = Depends(get_db),
):
    actor, _ = ctx
    if not settings.database_url.startswith("sqlite"):
        raise HTTPException(status_code=400, detail="Sao lưu nhanh qua API hiện hỗ trợ SQLite cục bộ (PostgreSQL dùng pg_dump).")
    bdir = ROOT_DIR / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    dst = bdir / f"manual_{stamp}.sqlite"
    db_path = Path(engine.url.database or (ROOT_DIR / "tlu_smartbook.db"))
    src_conn = sqlite3.connect(str(db_path))
    dst_conn = sqlite3.connect(str(dst))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()
    db.add(AuditLog(actor_user_id=actor.id, action="create_backup", entity_type="database", entity_id=dst.name))
    db.commit()
    return {"filename": dst.name, "size_bytes": dst.stat().st_size}


class RestoreBackupBody(BaseModel):
    filename: str


@router.post("/restore")
def restore_db_backup(
    body: RestoreBackupBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
    db: Session = Depends(get_db),
):
    actor, _ = ctx
    if not settings.database_url.startswith("sqlite"):
        raise HTTPException(status_code=400, detail="Khôi phục qua API hiện hỗ trợ SQLite cục bộ.")
    bdir = (ROOT_DIR / "backups").resolve()
    safe_name = Path(body.filename).name
    src = (bdir / safe_name).resolve()
    if not safe_name.endswith(".sqlite") or not src.is_relative_to(bdir) or not src.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp sao lưu hợp lệ.")
    db_path = Path(engine.url.database or (ROOT_DIR / "tlu_smartbook.db"))
    # Safety pre-restore snapshot
    pre = bdir / f"pre_restore_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.sqlite"
    live_conn = sqlite3.connect(str(db_path))
    pre_conn = sqlite3.connect(str(pre))
    live_conn.backup(pre_conn)
    pre_conn.close()
    live_conn.close()
    # Close pooled sessions cleanly before restoring
    db.close()
    engine.dispose()
    src_conn = sqlite3.connect(str(src))
    dst_conn = sqlite3.connect(str(db_path))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()
    return {"restored": safe_name, "pre_restore_snapshot": pre.name}
