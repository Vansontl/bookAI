"""SmartBook Teaching Studio: Lesson Plans, Exports (.pptx/.docx/.pdf/QR), Classes & Assignments."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import openpyxl
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import (
    get_user_role_assignments,
    has_scoped_book_role,
    has_system_admin_scope,
    hash_password,
    require_book_editor,
    require_roles,
)
from ..config import ROOT_DIR, settings
from ..database import get_db
from ..exporters import (
    export_lesson_to_docx,
    export_lesson_to_pdf,
    export_lesson_to_pptx,
    generate_qr_svg,
)
from ..models import (
    Assignment,
    Book,
    BookVersion,
    ClassMember,
    Classroom,
    LessonPlan,
    Profile,
    ReadingProgress,
    Role,
    RoleAssignment,
    StudentResponse,
    User,
)


router = APIRouter(prefix="/teaching", tags=["teaching"])


@router.get("/qr")
def get_qr_code(url: str = Query(..., min_length=1)):
    svg = generate_qr_svg(url)
    return Response(content=svg, media_type="image/svg+xml")


@router.get("/lessons")
def list_lessons(
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin", "reviewer")),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    rows = db.query(LessonPlan).order_by(LessonPlan.created_at.desc()).all()
    if not has_system_admin_scope(db, user):
        books_by_id = {b.id: b for b in db.query(Book).all()}
        rows = [
            lp for lp in rows
            if lp.lecturer_id == user.id or (lp.book_id and lp.book_id in books_by_id and has_scoped_book_role(db, user, roles, books_by_id[lp.book_id]))
        ]
    return {
        "items": [
            {
                "id": lp.id,
                "title": lp.title,
                "book_id": lp.book_id,
                "lecturer_id": lp.lecturer_id,
                "items": lp.items_json,
                "created_at": lp.created_at.isoformat(),
            }
            for lp in rows
        ]
    }


class LessonCreateBody(BaseModel):
    title: str
    book_id: str
    items: list[dict[str, Any]] = Field(default_factory=list)


@router.post("/lessons", status_code=201)
def create_lesson(
    body: LessonCreateBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    bk = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
    user = require_book_editor(db, ctx, bk, allowed_roles=("lecturer", "author", "editor", "system_admin", "unit_admin"))
    lp = LessonPlan(title=body.title, book_id=bk.id, lecturer_id=user.id, items_json=body.items)
    db.add(lp)
    db.commit()
    return {"id": lp.id, "title": lp.title}


@router.get("/lessons/{lesson_id}/export")
def export_lesson(
    lesson_id: str,
    format: str = Query("pptx", pattern="^(pptx|docx|pdf)$"),
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin", "unit_admin", "reviewer")),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    lp = db.query(LessonPlan).filter(LessonPlan.id == lesson_id).first()
    if not lp:
        raise HTTPException(status_code=404, detail="Không tìm thấy kế hoạch bài giảng.")
    book = db.query(Book).filter(Book.id == lp.book_id).first() if lp.book_id else None
    if lp.lecturer_id != user.id and not has_system_admin_scope(db, user, book):
        if book is None or not has_scoped_book_role(db, user, roles, book):
            raise HTTPException(status_code=403, detail="Bạn không có quyền xuất bài giảng của đơn vị/giáo trình khác.")
    book_title = book.title if book else "Giáo trình TLU SmartBook"
    export_dir = settings.storage_path / "exports" / "lessons"
    if format == "pptx":
        out = export_lesson_to_pptx(lp.title, book_title, lp.items_json or [], export_dir / f"{lp.id}.pptx")
        return FileResponse(str(out), media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation", filename=f"{lp.id}.pptx")
    if format == "docx":
        out = export_lesson_to_docx(lp.title, book_title, lp.items_json or [], export_dir / f"{lp.id}.docx")
        return FileResponse(str(out), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=f"{lp.id}.docx")
    out = export_lesson_to_pdf(lp.title, book_title, lp.items_json or [], export_dir / f"{lp.id}.pdf")
    return FileResponse(str(out), media_type="application/pdf", filename=f"{lp.id}.pdf")


@router.get("/classes")
def list_classes(
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "student", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    if has_system_admin_scope(db, user):
        classes = db.query(Classroom).all()
    elif "lecturer" in roles or "unit_admin" in roles:
        enrolled_ids = {m.class_id for m in db.query(ClassMember).filter(ClassMember.user_id == user.id).all()}
        scoped_courses = {sid for _, st, sid in get_user_role_assignments(db, user.id) if st == "course"}
        classes = [
            c for c in db.query(Classroom).all()
            if c.lecturer_id == user.id or c.id in enrolled_ids or (c.course_id and c.course_id in scoped_courses)
        ]
    else:
        classes = db.query(Classroom).join(ClassMember, ClassMember.class_id == Classroom.id).filter(ClassMember.user_id == user.id).all()
    out = []
    for c in classes:
        member_cnt = db.query(ClassMember).filter(ClassMember.class_id == c.id).count()
        assigns = db.query(Assignment).filter(Assignment.class_id == c.id).all()
        out.append({
            "id": c.id,
            "code": c.code,
            "name": c.name,
            "semester": c.semester,
            "member_count": member_cnt,
            "assignments": [
                {
                    "id": a.id,
                    "title": a.title,
                    "assignment_type": a.assignment_type,
                    "target_ref": a.target_ref_json,
                    "due_date": a.due_date.isoformat() if a.due_date else None,
                }
                for a in assigns
            ],
        })
    return {"items": out}


class ClassCreateBody(BaseModel):
    code: str
    name: str
    semester: str = "HK1-2026-2027"


@router.post("/classes", status_code=201)
def create_class(
    body: ClassCreateBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    if db.query(Classroom).filter(Classroom.code == body.code).first():
        raise HTTPException(status_code=400, detail="Mã lớp học đã tồn tại.")
    c = Classroom(code=body.code, name=body.name, semester=body.semester, lecturer_id=user.id)
    db.add(c)
    db.commit()
    return {"id": c.id, "code": c.code, "name": c.name}


@router.post("/classes/{class_id}/members/import-excel")
async def import_class_members_excel(
    class_id: str,
    file: UploadFile = File(...),
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    c = db.query(Classroom).filter(Classroom.id == class_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Không tìm thấy lớp học.")
    if c.lecturer_id != user.id and not has_system_admin_scope(db, user):
        raise HTTPException(status_code=403, detail="Chỉ giảng viên phụ trách lớp hoặc quản trị viên mới được nhập danh sách sinh viên.")
    raw = await file.read()
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True)
    ws = wb.active
    student_role = db.query(Role).filter(Role.name == "student").first()
    added = 0
    for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row or not row[0]:
            continue
        email = str(row[0]).strip().lower()
        full_name = str(row[1]).strip() if len(row) > 1 and row[1] else email.split("@")[0]
        code = str(row[2]).strip() if len(row) > 2 and row[2] else None
        if "@" not in email:
            continue
        u = db.query(User).filter(User.email == email).first()
        if not u:
            u = User(email=email, password_hash=hash_password("tlu123456"), full_name=full_name)
            db.add(u)
            db.flush()
            db.add(Profile(user_id=u.id, student_or_staff_code=code))
            if student_role:
                db.add(RoleAssignment(user_id=u.id, role_id=student_role.id, scope_type="global", scope_id="global"))
        if not db.query(ClassMember).filter(ClassMember.class_id == c.id, ClassMember.user_id == u.id).first():
            db.add(ClassMember(class_id=c.id, user_id=u.id))
            added += 1
    db.commit()
    return {"class_id": c.id, "added_members": added}


class AssignmentCreateBody(BaseModel):
    class_id: str
    title: str
    assignment_type: str  # reading | lab | quiz | case_study
    target_ref: dict[str, Any] = Field(default_factory=dict)


@router.post("/assignments", status_code=201)
def create_assignment(
    body: AssignmentCreateBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    a = Assignment(class_id=body.class_id, title=body.title, assignment_type=body.assignment_type, target_ref_json=body.target_ref, created_by=user.id)
    db.add(a)
    db.commit()
    return {"id": a.id, "title": a.title}


@router.get("/classes/{class_id}/progress")
def get_class_progress(
    class_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    c = db.query(Classroom).filter(Classroom.id == class_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Không tìm thấy lớp học.")
    if c.lecturer_id != user.id and not has_system_admin_scope(db, user):
        raise HTTPException(status_code=403, detail="Không có quyền xem tiến độ lớp học phần của giảng viên khác.")
    members = db.query(User).join(ClassMember, ClassMember.user_id == User.id).filter(ClassMember.class_id == class_id).all()
    report = []
    for m in members:
        rps = db.query(ReadingProgress).filter(ReadingProgress.user_id == m.id).all()
        resps = db.query(StudentResponse).filter(StudentResponse.user_id == m.id, StudentResponse.is_submitted.is_(True)).count()
        avg_pct = round(sum(p.completion_pct for p in rps) / len(rps), 1) if rps else 0.0
        report.append({
            "user_id": m.id,
            "full_name": m.full_name,
            "email": m.email,
            "avg_reading_pct": avg_pct,
            "submitted_responses": resps,
        })
    return {"class_id": class_id, "students": report}
