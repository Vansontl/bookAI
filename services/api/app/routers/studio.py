"""SmartBook Author Studio: multi-textbook ingestion wizard, review workflow, offline AI jobs, and .smartbook.zip packages."""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

import pymupdf
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..auth import (
    get_user_role_assignments,
    has_scoped_book_role,
    has_system_admin_scope,
    require_book_editor,
    require_roles,
)
from ..config import ROOT_DIR, settings
from ..database import get_db
from ..models import (
    AuditLog,
    Book,
    BookVersion,
    Chapter,
    ContentReview,
    CoverageItem,
    Hotspot,
    Page,
    Resource,
    ReviewQuestion,
    Role,
    RoleAssignment,
    Section,
    Simulation,
    SmartLesson,
    SourceFile,
    User,
)
from ..package_manager import export_smartbook_package, validate_and_preview_smartbook_zip
from services.document_processor.extractor import analyze_chapter_docx
from services.knowledge_engine.assistant import normalize_vi


router = APIRouter(tags=["studio-packages"])


class CreateBookBody(BaseModel):
    slug: str
    title: str
    subtitle: str | None = None
    domain: str = "generic_textbook"
    language: str = "vi"
    authors: list[str] = []
    description: str | None = None
    access_scope: str = "authenticated"
    version_label: str = "v1.0"
    organization_id: str | None = None
    academic_unit_id: str | None = None
    department_id: str | None = None


@router.post("/studio/books", status_code=201)
def create_book(
    body: CreateBookBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    slug = re.sub(r"[^a-z0-9\-]", "-", body.slug.lower()).strip("-")
    if db.query(Book).filter(Book.slug == slug).first():
        raise HTTPException(status_code=400, detail="Mã slug giáo trình đã tồn tại.")

    assignments = get_user_role_assignments(db, user.id)
    is_sys = has_system_admin_scope(db, user)
    unit_id = body.academic_unit_id
    dept_id = body.department_id
    org_id = body.organization_id
    if not is_sys:
        allowed_units = {sid for _, st, sid in assignments if st in {"academic_unit", "unit"}}
        if unit_id and allowed_units and unit_id not in allowed_units:
            raise HTTPException(status_code=403, detail="Bạn không có quyền tạo giáo trình cho đơn vị khác.")
        if not unit_id and allowed_units:
            unit_id = next(iter(allowed_units))
        if not org_id:
            allowed_orgs = {sid for _, st, sid in assignments if st == "organization"}
            if allowed_orgs:
                org_id = next(iter(allowed_orgs))
        if not dept_id:
            allowed_depts = {sid for _, st, sid in assignments if st == "department"}
            if allowed_depts:
                dept_id = next(iter(allowed_depts))

    book = Book(
        slug=slug,
        title=body.title,
        subtitle=body.subtitle,
        domain=body.domain,
        language=body.language,
        authors_json=body.authors,
        description=body.description,
        access_scope=body.access_scope,
        organization_id=org_id,
        academic_unit_id=unit_id,
        department_id=dept_id,
        status="draft",
    )
    db.add(book)
    db.flush()
    ver = BookVersion(book_id=book.id, version_label=body.version_label, status="draft", is_current=True)
    db.add(ver)
    db.flush()
    ver.storage_dir = f"storage/pdf/{book.id}/{ver.id}"
    # Grant creator scoped 'book' ownership so they can manage their created textbook regardless of hierarchy gaps
    author_role = db.query(Role).filter(Role.name.in_(["author", "lecturer", "editor"])).first()
    if author_role:
        db.add(RoleAssignment(user_id=user.id, role_id=author_role.id, scope_type="book", scope_id=book.id))
    db.add(AuditLog(actor_user_id=user.id, action="create_book", entity_type="book", entity_id=book.id))
    db.commit()
    return {"book_id": book.id, "slug": book.slug, "version_id": ver.id}


@router.post("/studio/books/{book_id}/ingest")
async def ingest_book_document(
    book_id: str,
    file: UploadFile = File(...),
    chapter_number: int = Form(1),
    chapter_title: str = Form("Chương 1"),
    version_id: str | None = Form(None),
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    """Ingest a PDF or DOCX textbook/document into a mutable book version with immutable hash-isolated paths."""
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    user = require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    if version_id:
        ver = db.query(BookVersion).filter(BookVersion.id == version_id, BookVersion.book_id == book.id).first()
    else:
        # Target an active draft if one exists, otherwise inspect current version (rejects 409 if published)
        ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.status.in_(["draft", "revision_required"])).order_by(BookVersion.created_at.desc()).first()
        if not ver:
            ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên bản giáo trình.")
    if ver.status in {"approved", "published", "archived"}:
        raise HTTPException(
            status_code=409,
            detail="Phiên bản đã phê duyệt/xuất bản là bất biến. Hãy tạo phiên bản mới (/studio/books/{book_id}/versions) để cập nhật.",
        )

    raw = await file.read()
    if len(raw) > 80 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Tệp vượt quá giới hạn 80 MB.")
    orig_name = Path(file.filename or "document.pdf").name
    ext = Path(orig_name).suffix.lower()
    if ext not in {".pdf", ".docx"}:
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ tệp .pdf hoặc .docx.")

    sha = hashlib.sha256(raw).hexdigest()
    orig_dir = settings.storage_path / "originals" / book.id / ver.id
    pdf_dir = settings.storage_path / "pdf" / book.id / ver.id
    img_dir = settings.storage_path / "images" / book.id / ver.id
    orig_dir.mkdir(parents=True, exist_ok=True)
    pdf_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    saved_src = orig_dir / f"{sha[:12]}_{orig_name}"
    if not saved_src.exists():
        saved_src.write_bytes(raw)
    ver.storage_dir = str(pdf_dir.relative_to(ROOT_DIR))
    ver.source_bundle_sha256 = sha

    db.add(
        SourceFile(
            book_version_id=ver.id,
            chapter_number=chapter_number,
            filename=orig_name,
            storage_path=str(saved_src.relative_to(ROOT_DIR)),
            mime_type=file.content_type or "application/octet-stream",
            file_size_bytes=len(raw),
            sha256_hash=sha,
            is_immutable=True,
            imported_by=user.id,
        )
    )

    pdf_path = pdf_dir / f"{book.slug}_{ver.id[:8]}.pdf"
    docx_analysis = None
    if ext == ".docx":
        # Convert DOCX to PDF via MS Word COM if available
        try:
            from scripts.convert_docx_to_pdf import convert_with_word
            temp_pdf = pdf_dir / f"chapter_{chapter_number}.pdf"
            convert_with_word(saved_src, temp_pdf)
            if pdf_path.exists():
                m = pymupdf.open(str(pdf_path))
                add_doc = pymupdf.open(str(temp_pdf))
                offset = len(m)
                m.insert_pdf(add_doc)
                m.save(str(pdf_path))
                m.close()
                add_doc.close()
            else:
                temp_pdf.replace(pdf_path)
                offset = 0
            docx_analysis = analyze_chapter_docx(
                saved_src, pdf_dir / f"chapter_{chapter_number}.pdf" if (pdf_dir / f"chapter_{chapter_number}.pdf").exists() else pdf_path,
                chapter_number=chapter_number, media_out_dir=img_dir, global_page_offset=offset, domain=book.domain,
            )
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Chuyển đổi Word -> PDF thất bại: {exc}") from exc
    else:
        if pdf_path.exists():
            m = pymupdf.open(str(pdf_path))
            offset = len(m)
            add_doc = pymupdf.open(str(saved_src))
            m.insert_pdf(add_doc)
            m.save(str(pdf_path))
            m.close()
            add_doc.close()
        else:
            pdf_path.write_bytes(raw)
            offset = 0

    pdf_doc = pymupdf.open(str(pdf_path))
    ver.approved_pdf_path = str(pdf_path.relative_to(ROOT_DIR))
    ver.approved_pdf_sha256 = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    ver.total_pdf_pages = len(pdf_doc)

    # Index pages & auto-extract sections
    ch = db.query(Chapter).filter(Chapter.book_version_id == ver.id, Chapter.chapter_number == chapter_number).first()
    if not ch:
        ch = Chapter(
            book_version_id=ver.id,
            chapter_number=chapter_number,
            title=docx_analysis.title if docx_analysis else chapter_title,
            pdf_page_start=offset + 1,
            pdf_page_end=len(pdf_doc),
            printed_page_start=offset + 1,
            printed_page_end=len(pdf_doc),
        )
        db.add(ch)
        db.flush()

    created_pages = []
    for p_idx in range(offset, len(pdf_doc)):
        pg = pdf_doc[p_idx]
        txt = pg.get_text("text")
        pg_rec = db.query(Page).filter(Page.book_version_id == ver.id, Page.pdf_page_index == p_idx + 1).first()
        if not pg_rec:
            pg_rec = Page(
                book_version_id=ver.id,
                chapter_id=ch.id,
                pdf_page_index=p_idx + 1,
                printed_page_number=p_idx + 1,
                width_pt=float(pg.rect.width),
                height_pt=float(pg.rect.height),
                text_content=txt,
                text_normalized=normalize_vi(txt),
            )
            db.add(pg_rec)
            db.flush()
        created_pages.append(pg_rec)

        # Auto-detect headings in PDF when uploaded directly as PDF
        if ext == ".pdf":
            for line_i, line in enumerate(txt.splitlines()):
                line_s = line.strip()
                m_sec = re.match(r"^(\d+(?:\.\d+){0,2})\.?\s+(.{4,90})$", line_s)
                if m_sec:
                    sec = Section(
                        chapter_id=ch.id,
                        code=m_sec.group(1),
                        title=m_sec.group(2),
                        level=m_sec.group(1).count(".") + 1,
                        sort_order=p_idx * 100 + line_i,
                        pdf_page_index=p_idx + 1,
                        printed_page_number=p_idx + 1,
                    )
                    db.add(sec)
                    db.flush()
                    db.add(CoverageItem(book_version_id=ver.id, section_id=sec.id, analyzed_status="done", review_status="pending_review"))

    if docx_analysis:
        for s_i, sec_d in enumerate(docx_analysis.sections):
            sec = Section(
                chapter_id=ch.id,
                code=sec_d["code"],
                title=sec_d["title"],
                level=sec_d["level"],
                sort_order=s_i,
                pdf_page_index=sec_d.get("global_pdf_page") or (offset + 1),
                printed_page_number=sec_d.get("global_pdf_page") or (offset + 1),
                bbox_json=sec_d.get("bbox"),
            )
            db.add(sec)
            db.flush()
            db.add(CoverageItem(book_version_id=ver.id, section_id=sec.id, analyzed_status="done", review_status="pending_review"))
        for rq in docx_analysis.review_questions:
            db.add(
                ReviewQuestion(
                    book_version_id=ver.id,
                    chapter_id=ch.id,
                    order_in_chapter=rq["order_in_chapter"],
                    question_text=rq["question_text"],
                    pdf_page_index=rq.get("global_pdf_page") or (offset + 1),
                    printed_page_number=rq.get("global_pdf_page") or (offset + 1),
                    hints_level1=f"Đọc lại Chương {chapter_number}, trang {rq.get('global_pdf_page') or (offset + 1)}.",
                    hints_level2="Xác định các yếu tố chính, điều kiện áp dụng và tiêu chuẩn kỹ thuật/pháp lý liên quan.",
                    hints_level3="Lập dàn ý 3 phần: Khái niệm/Căn cứ -> Phân tích cơ chế -> Kết luận áp dụng thực tiễn.",
                    review_status="pending_review",
                )
            )

    ver.total_chapters = db.query(Chapter).filter(Chapter.book_version_id == ver.id).count()
    pdf_doc.close()
    db.add(AuditLog(actor_user_id=user.id, action="ingest_document", entity_type="book_version", entity_id=ver.id, details_json={"file": orig_name, "sha256": sha}))
    db.commit()
    return {
        "book_id": book.id,
        "version_id": ver.id,
        "total_pdf_pages": ver.total_pdf_pages,
        "source_sha256": sha,
        "chapter_id": ch.id,
    }


ALLOWED_REVIEW_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"pending_review", "generating", "archived"},
    "generating": {"pending_review", "revision_required", "draft"},
    "pending_review": {"revision_required", "approved", "archived"},
    "revision_required": {"pending_review", "draft", "archived"},
    "approved": {"published", "revision_required", "archived"},
    "published": {"archived"},
    "archived": {"draft", "approved", "published"},
}


def _resolve_review_target_book(db: Session, target_type: str, obj: Any) -> Book | None:
    if target_type == "book_version":
        return db.query(Book).filter(Book.id == obj.book_id).first()
    if target_type in {"hotspot", "simulation", "smart_lesson"}:
        return db.query(Book).filter(Book.id == obj.book_id).first() if getattr(obj, "book_id", None) else None
    if target_type == "resource":
        if getattr(obj, "book_id", None):
            return db.query(Book).filter(Book.id == obj.book_id).first()
        from ..models import ResourceLink
        lk = db.query(ResourceLink).filter(ResourceLink.resource_id == obj.id).first()
        if lk:
            bv = db.query(BookVersion).filter(BookVersion.id == lk.book_version_id).first()
            if bv:
                return db.query(Book).filter(Book.id == bv.book_id).first()
        return None
    if target_type == "review_question":
        bv = db.query(BookVersion).filter(BookVersion.id == obj.book_version_id).first()
        return db.query(Book).filter(Book.id == bv.book_id).first() if bv else None
    return None


class NewVersionBody(BaseModel):
    version_label: str


@router.get("/studio/books/{book_id}/versions")
def list_book_versions(
    book_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "reviewer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "reviewer", "system_admin", "unit_admin"))
    vers = db.query(BookVersion).filter(BookVersion.book_id == book.id).order_by(BookVersion.created_at.desc()).all()
    return {
        "book_id": book.id,
        "items": [
            {
                "id": v.id,
                "version_label": v.version_label,
                "status": v.status,
                "is_current": v.is_current,
                "parent_version_id": v.parent_version_id,
                "rollback_from_version_id": v.rollback_from_version_id,
                "storage_dir": v.storage_dir,
                "approved_pdf_path": v.approved_pdf_path,
                "approved_pdf_sha256": v.approved_pdf_sha256,
                "total_pdf_pages": v.total_pdf_pages,
                "created_at": v.created_at.isoformat() if v.created_at else None,
            }
            for v in vers
        ],
    }


@router.post("/studio/books/{book_id}/versions", status_code=201)
def create_book_version(
    book_id: str,
    body: NewVersionBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    """Create a new mutable draft version while keeping active published versions intact and immutable."""
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    user = require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    label = body.version_label.strip()
    existing = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.version_label == label).first()
    if existing:
        raise HTTPException(status_code=400, detail="Nhãn phiên bản đã tồn tại.")
    prev_current = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    keep_published_current = prev_current is not None and prev_current.status == "published"
    if not keep_published_current:
        db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).update({"is_current": False})
    nv = BookVersion(
        book_id=book.id,
        version_label=label,
        status="draft",
        is_current=not keep_published_current,
        parent_version_id=prev_current.id if prev_current else None,
    )
    db.add(nv)
    db.flush()
    nv.storage_dir = f"storage/pdf/{book.id}/{nv.id}"
    db.add(AuditLog(actor_user_id=user.id, action="create_book_version", entity_type="book_version", entity_id=nv.id, details_json={"version_label": nv.version_label, "parent_version_id": nv.parent_version_id}))
    db.commit()
    return {"book_id": book.id, "version_id": nv.id, "version_label": nv.version_label, "status": nv.status, "is_current": nv.is_current, "storage_dir": nv.storage_dir}


@router.post("/studio/books/{book_id}/versions/{version_id}/rollback")
def rollback_book_version(
    book_id: str,
    version_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("reviewer", "lecturer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    """Roll back the active serving BookVersion to an immutable previously approved/published/archived snapshot."""
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    user = require_book_editor(db, ctx, book, allowed_roles=("reviewer", "lecturer", "system_admin", "unit_admin"))
    target = db.query(BookVersion).filter(BookVersion.id == version_id, BookVersion.book_id == book.id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên bản đích để khôi phục.")
    if target.status not in {"approved", "published", "archived"}:
        raise HTTPException(status_code=400, detail="Chỉ có thể rollback về phiên bản đã được phê duyệt hoặc xuất bản.")

    prev_current = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).update({"is_current": False})
    target.is_current = True
    if target.status == "archived":
        target.status = "published"
    target.rollback_from_version_id = prev_current.id if prev_current else None
    if target.status == "published":
        book.status = "published"
    db.add(AuditLog(
        actor_user_id=user.id,
        action="rollback_book_version",
        entity_type="book_version",
        entity_id=target.id,
        details_json={"from_version_id": prev_current.id if prev_current else None, "to_version_id": target.id},
    ))
    db.commit()
    return {
        "book_id": book.id,
        "active_version_id": target.id,
        "version_label": target.version_label,
        "status": target.status,
        "rollback_from_version_id": target.rollback_from_version_id,
    }


class ReviewTransitionBody(BaseModel):
    target_type: str  # book_version | hotspot | resource | simulation | smart_lesson | review_question
    target_id: str
    to_status: str  # draft | pending_review | revision_required | approved | published | archived
    comment: str | None = None


@router.post("/studio/reviews/transition")
def transition_review_status(
    body: ReviewTransitionBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("reviewer", "lecturer", "system_admin", "unit_admin", "author", "editor")),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    valid = {"draft", "generating", "pending_review", "revision_required", "approved", "published", "archived"}
    if body.to_status not in valid:
        raise HTTPException(status_code=400, detail="Trạng thái kiểm duyệt không hợp lệ.")
    if body.to_status in {"approved", "published"} and not {"reviewer", "system_admin", "unit_admin", "lecturer"}.intersection(roles):
        raise HTTPException(status_code=403, detail="Chỉ người có quyền kiểm duyệt mới được phê duyệt hoặc xuất bản.")

    model_map = {
        "book_version": BookVersion,
        "hotspot": Hotspot,
        "resource": Resource,
        "simulation": Simulation,
        "smart_lesson": SmartLesson,
        "review_question": ReviewQuestion,
    }
    cls = model_map.get(body.target_type)
    if not cls:
        raise HTTPException(status_code=400, detail="Loại đối tượng kiểm duyệt không được hỗ trợ.")
    obj = db.query(cls).filter(cls.id == body.target_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Không tìm thấy đối tượng.")

    target_book = _resolve_review_target_book(db, body.target_type, obj)
    if target_book is not None:
        require_book_editor(db, ctx, target_book, allowed_roles=("reviewer", "lecturer", "system_admin", "unit_admin", "author", "editor"))
    elif not has_system_admin_scope(db, user):
        raise HTTPException(status_code=403, detail="Đối tượng chưa gắn giáo trình chỉ được quản trị hệ thống kiểm duyệt.")

    prev = getattr(obj, "status", getattr(obj, "review_status", "draft"))
    if body.to_status != prev and body.to_status not in ALLOWED_REVIEW_TRANSITIONS.get(prev, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Chuyển trạng thái không hợp lệ theo quy trình kiểm duyệt: '{prev}' -> '{body.to_status}'.",
        )

    if hasattr(obj, "status"):
        obj.status = body.to_status
    if hasattr(obj, "review_status"):
        obj.review_status = body.to_status
    if hasattr(obj, "expert_verified"):
        obj.expert_verified = body.to_status in {"approved", "published"} and bool({"reviewer", "lecturer", "system_admin", "unit_admin"}.intersection(roles))
    if hasattr(obj, "reviewed_by"):
        obj.reviewed_by = user.id
    if hasattr(obj, "approved_by") and body.to_status in {"approved", "published"}:
        obj.approved_by = user.id
    if body.target_type == "book_version" and body.to_status == "published":
        db.query(BookVersion).filter(BookVersion.book_id == obj.book_id, BookVersion.id != obj.id, BookVersion.is_current.is_(True)).update({"is_current": False})
        obj.is_current = True
        bk = db.query(Book).filter(Book.id == obj.book_id).first()
        if bk:
            bk.status = "published"
    db.add(ContentReview(target_type=body.target_type, target_id=body.target_id, from_status=prev, to_status=body.to_status, reviewer_id=user.id, comment=body.comment))
    db.add(AuditLog(actor_user_id=user.id, action="review_transition", entity_type=body.target_type, entity_id=body.target_id, details_json={"from": prev, "to": body.to_status}))
    db.commit()
    return {"target_id": body.target_id, "from_status": prev, "to_status": body.to_status}


@router.get("/studio/books/{book_id}/editorial-job")
def export_offline_editorial_job(
    book_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    chapters = db.query(Chapter).filter(Chapter.book_version_id == ver.id).all() if ver else []
    rqs = db.query(ReviewQuestion).filter(ReviewQuestion.book_version_id == ver.id).all() if ver else []
    return {
        "job_type": "antigravity_offline_editorial_bundle",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "book": {"id": book.id, "title": book.title, "domain": book.domain},
        "instructions": "Xử lý ngoại tuyến bằng Antigravity rồi nhập kết quả qua POST /api/v1/studio/books/{book_id}/editorial-job/import.",
        "chapters": [{"id": c.id, "chapter_number": c.chapter_number, "title": c.title} for c in chapters],
        "review_questions_needing_review": [{"id": q.id, "question_text": q.question_text, "status": q.review_status} for q in rqs],
    }


@router.post("/studio/books/{book_id}/editorial-job/import")
def import_offline_editorial_job(
    book_id: str,
    payload: dict[str, Any],
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    user = require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    imported_count = 0
    for item in payload.get("resources", []):
        res = Resource(
            slug=item["slug"],
            title=item["title"],
            resource_type=item.get("resource_type", "explanation"),
            domain=book.domain,
            book_id=book.id,
            access_scope=book.access_scope or "authenticated",
            description=item.get("description"),
            body_json=item.get("body", {}),
            source_citation=item.get("source_citation"),
            is_ai_generated=True,
            ai_label="Biên tập ngoại tuyến qua Antigravity – Chờ kiểm duyệt",
            status="pending_review",
            created_by=user.id,
        )
        db.add(res)
        imported_count += 1
    db.commit()
    return {"imported_resources": imported_count, "status": "pending_review"}


@router.get("/packages/{book_id}/export")
def download_smartbook_package(
    book_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    require_book_editor(db, ctx, book, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    zip_path = export_smartbook_package(db, book.id)
    return FileResponse(str(zip_path), media_type="application/zip", filename=zip_path.name)


@router.post("/packages/validate")
async def validate_smartbook_package(
    file: UploadFile = File(...),
    _ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin")),
):
    raw = await file.read()
    tmp_dir = settings.storage_path / "packages" / "tmp_uploads"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename or "package.smartbook.zip").name
    tmp_zip = tmp_dir / safe_name
    tmp_zip.write_bytes(raw)
    try:
        preview = validate_and_preview_smartbook_zip(tmp_zip)
        return preview
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
