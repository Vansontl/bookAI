"""Smart Classroom API Router — Lessons, Timeline Events, Live Lesson Studio & Progress."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..auth import (
    EDITOR_ROLES,
    ensure_book_access,
    get_current_user_optional,
    get_current_user_required,
    has_scoped_book_role,
    require_book_editor,
    require_roles,
)
from ..database import get_db
from ..models import (
    Book,
    BookVersion,
    Chapter,
    Figure,
    LectureSession,
    LessonSegment,
    LessonTimelineEvent,
    LessonVersion,
    Page,
    Simulation,
    SimulationManifest,
    SmartLesson,
    User,
)
from services.avatar_runtime.lipsync_provider import generate_avatar_speech_response
from services.knowledge_engine.classroom_engine import (
    VALID_TIMELINE_EVENTS,
    ensure_default_lessons_and_manifests,
)

router = APIRouter(prefix="/classroom", tags=["classroom"])


def _extract_page_excerpt(text: str | None, keywords: list[str] | None) -> str | None:
    if not text:
        return None
    cleaned = " ".join(text.split())
    if not cleaned:
        return None
    low = cleaned.lower()
    pos = -1
    for kw in (keywords or []):
        idx = low.find(kw.lower())
        if idx >= 0:
            pos = idx
            break
    if pos < 0:
        return cleaned[:240] + ("..." if len(cleaned) > 240 else "")
    start = max(0, pos - 60)
    end = min(len(cleaned), pos + 200)
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(cleaned) else ""
    return f"{prefix}{cleaned[start:end]}{suffix}"


def _serialize_lesson(db: Session, lesson: SmartLesson) -> dict[str, Any]:
    ver = (
        db.query(LessonVersion)
        .filter(LessonVersion.lesson_id == lesson.id)
        .order_by(LessonVersion.version_number.desc())
        .first()
    )
    ch = db.query(Chapter).filter(Chapter.id == lesson.chapter_id).first() if lesson.chapter_id else None
    bver_id = lesson.book_version_id
    if not bver_id and lesson.book_id:
        cur_bv = db.query(BookVersion).filter(BookVersion.book_id == lesson.book_id, BookVersion.is_current.is_(True)).first()
        bver_id = cur_bv.id if cur_bv else None

    segments: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    if ver:
        raw_segs = (
            db.query(LessonSegment)
            .filter(LessonSegment.lesson_version_id == ver.id)
            .order_by(LessonSegment.segment_index)
            .all()
        )
        page_nums = sorted({s.page_number for s in raw_segs if s.page_number})
        pages_by_num: dict[int, Page] = (
            {p.pdf_page_index: p for p in db.query(Page).filter(Page.book_version_id == bver_id, Page.pdf_page_index.in_(page_nums)).all()}
            if (bver_id and page_nums)
            else {}
        )
        figs_by_num: dict[int, Figure] = {}
        if bver_id and page_nums:
            for f in db.query(Figure).filter(Figure.book_version_id == bver_id, Figure.pdf_page_index.in_(page_nums)).all():
                figs_by_num.setdefault(f.pdf_page_index, f)
        sim_slugs = list({s.simulation_slug for s in raw_segs if s.simulation_slug})
        sims_by_slug = (
            {sm.slug: sm for sm in db.query(Simulation).filter(Simulation.slug.in_(sim_slugs)).all()}
            if sim_slugs
            else {}
        )

        for seg in raw_segs:
            pg_obj = pages_by_num.get(seg.page_number) if seg.page_number else None
            ht = seg.highlight_target_json or {}
            fg_obj = figs_by_num.get(seg.page_number) if seg.page_number else None
            linked_fig = None
            if fg_obj:
                render_img = next(
                    (p for p in (fg_obj.extracted_image_paths_json or []) if p and p.lower().endswith((".png", ".jpeg", ".jpg", ".webp"))),
                    None,
                )
                linked_fig = {
                    "figure_code": fg_obj.figure_code,
                    "caption": fg_obj.caption,
                    "image_url": render_img,
                }
            sim_obj = sims_by_slug.get(seg.simulation_slug) if seg.simulation_slug else None
            segments.append(
                {
                    "id": seg.id,
                    "segment_index": seg.segment_index,
                    "title": seg.title,
                    "start_sec": seg.start_sec,
                    "end_sec": seg.end_sec,
                    "narration_text": seg.narration_text,
                    "page_number": seg.page_number,
                    "highlight_target": ht,
                    "book_excerpt": _extract_page_excerpt(pg_obj.text_content if pg_obj else None, ht.get("keywords")),
                    "linked_figure": linked_fig,
                    "simulation_slug": seg.simulation_slug,
                    "simulation_stage": seg.simulation_stage,
                    "simulation_video_url": sim_obj.video_url if sim_obj else None,
                    "camera_preset": seg.camera_preset,
                    "avatar_state": seg.avatar_state,
                    "avatar_video_url": seg.avatar_video_url,
                    "question_prompt": seg.question_prompt,
                    "pause_for_question": seg.pause_for_question,
                    "source_ref": seg.source_ref,
                }
            )
        for ev in (
            db.query(LessonTimelineEvent)
            .filter(LessonTimelineEvent.lesson_version_id == ver.id)
            .order_by(LessonTimelineEvent.timestamp_sec)
            .all()
        ):
            events.append(
                {
                    "id": ev.id,
                    "segment_id": ev.segment_id,
                    "timestamp_sec": ev.timestamp_sec,
                    "event_type": ev.event_type,
                    "payload": ev.payload_json,
                }
            )
    return {
        "id": lesson.id,
        "book_id": lesson.book_id,
        "chapter_number": ch.chapter_number if ch else None,
        "slug": lesson.slug,
        "title": lesson.title,
        "lesson_mode": lesson.lesson_mode,
        "learning_objectives": lesson.learning_objectives_json or [],
        "estimated_duration_sec": lesson.estimated_duration_sec,
        "review_status": lesson.review_status,
        "expert_verified": lesson.expert_verified,
        "version_id": ver.id if ver else None,
        "version_number": ver.version_number if ver else 1,
        "segments": segments,
        "events": events,
    }


@router.get("/lessons")
def list_smart_lessons(
    book_id: str | None = None,
    chapter_number: int | None = None,
    mode: str | None = None,
    include_drafts: bool = False,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    ensure_default_lessons_and_manifests(db)
    user, roles = ctx
    if book_id:
        book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
        ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
        book_id = book.id

    q = db.query(SmartLesson)
    if book_id:
        q = q.filter(SmartLesson.book_id == book_id)
    if mode:
        q = q.filter(SmartLesson.lesson_mode == mode)

    books_by_id = {b.id: b for b in db.query(Book).all()}
    items = []
    for lsn in q.all():
        bk = books_by_id.get(lsn.book_id) if lsn.book_id else None
        if bk:
            try:
                ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
            except HTTPException:
                continue
        can_draft = include_drafts and has_scoped_book_role(db, user, roles, bk)
        if lsn.review_status not in ("approved", "published") and not can_draft:
            continue
        ser = _serialize_lesson(db, lsn)
        if chapter_number is not None and ser["chapter_number"] != chapter_number:
            continue
        items.append(ser)
    items.sort(key=lambda x: (x["chapter_number"] or 99, x["title"]))
    return {"items": items}


@router.get("/lessons/{lesson_id}")
def get_smart_lesson(
    lesson_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    ensure_default_lessons_and_manifests(db)
    user, roles = ctx
    lsn = db.query(SmartLesson).filter((SmartLesson.id == lesson_id) | (SmartLesson.slug == lesson_id)).first()
    if not lsn:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng thông minh.")
    book = db.query(Book).filter(Book.id == lsn.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình của bài giảng.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    if lsn.review_status not in ("approved", "published") and not has_scoped_book_role(db, user, roles, book):
        raise HTTPException(status_code=403, detail="Bài giảng đang chờ kiểm duyệt, chưa phát hành cho sinh viên.")
    return _serialize_lesson(db, lsn)


class SegmentInput(BaseModel):
    segment_index: int
    title: str
    start_sec: float = 0.0
    end_sec: float = 20.0
    narration_text: str
    page_number: int | None = None
    simulation_slug: str | None = None
    simulation_stage: int | None = None
    camera_preset: str | None = "overview"
    avatar_state: str = "explaining"
    question_prompt: str | None = None
    pause_for_question: bool = False
    source_ref: str | None = None


class CreateLessonBody(BaseModel):
    book_id: str
    chapter_number: int | None = None
    slug: str
    title: str
    lesson_mode: str = "standard_10_20m"
    learning_objectives: list[str] = []
    segments: list[SegmentInput]


@router.post("/lessons", status_code=201)
def create_smart_lesson(
    body: CreateLessonBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", *EDITOR_ROLES)),
    db: Session = Depends(get_db),
):
    bk = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
    user = require_book_editor(db, ctx, bk)
    if db.query(SmartLesson).filter(SmartLesson.slug == body.slug).first():
        raise HTTPException(status_code=409, detail="Slug bài giảng đã tồn tại.")

    ch = None
    if body.chapter_number is not None:
        ch = (
            db.query(Chapter)
            .filter(Chapter.chapter_number == body.chapter_number)
            .first()
        )
    lsn = SmartLesson(
        book_id=body.book_id,
        chapter_id=ch.id if ch else None,
        slug=body.slug,
        title=body.title,
        lesson_mode=body.lesson_mode,
        learning_objectives_json=body.learning_objectives,
        estimated_duration_sec=int(max([s.end_sec for s in body.segments] or [180])),
        review_status="draft",
        expert_verified=False,
        created_by=user.id,
    )
    db.add(lsn)
    db.flush()
    lv = LessonVersion(lesson_id=lsn.id, version_number=1, changelog="Tạo bài giảng từ Lesson Studio", is_published=False)
    db.add(lv)
    db.flush()
    for sg in body.segments:
        rec = LessonSegment(
            lesson_version_id=lv.id,
            segment_index=sg.segment_index,
            title=sg.title,
            start_sec=sg.start_sec,
            end_sec=sg.end_sec,
            narration_text=sg.narration_text,
            page_number=sg.page_number,
            simulation_slug=sg.simulation_slug,
            simulation_stage=sg.simulation_stage,
            camera_preset=sg.camera_preset,
            avatar_state=sg.avatar_state,
            question_prompt=sg.question_prompt,
            pause_for_question=sg.pause_for_question,
            source_ref=sg.source_ref,
        )
        db.add(rec)
        db.flush()
        if sg.page_number:
            db.add(
                LessonTimelineEvent(
                    lesson_version_id=lv.id,
                    segment_id=rec.id,
                    timestamp_sec=sg.start_sec,
                    event_type="OPEN_BOOK_PAGE",
                    payload_json={"pdf_page_index": sg.page_number},
                )
            )
    db.commit()
    return _serialize_lesson(db, lsn)


class RenderSegmentBody(BaseModel):
    segment_id: str
    mode: str = "viseme"


@router.post("/lessons/{lesson_id}/render-segment")
def render_single_lesson_segment(
    lesson_id: str,
    body: RenderSegmentBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", *EDITOR_ROLES)),
    db: Session = Depends(get_db),
):
    lsn = db.query(SmartLesson).filter((SmartLesson.id == lesson_id) | (SmartLesson.slug == lesson_id)).first()
    if not lsn:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng.")
    bk = db.query(Book).filter(Book.id == lsn.book_id).first()
    user = require_book_editor(db, ctx, bk)
    seg = (
        db.query(LessonSegment)
        .join(LessonVersion, LessonVersion.id == LessonSegment.lesson_version_id)
        .filter(LessonSegment.id == body.segment_id, LessonVersion.lesson_id == lsn.id)
        .first()
    )
    if not seg:
        raise HTTPException(status_code=404, detail="Không tìm thấy phân đoạn bài giảng.")

    res = generate_avatar_speech_response(
        db,
        original_text=seg.narration_text,
        mode=body.mode,
        book_id=lsn.book_id,
        book_version_id=lsn.book_version_id,
        content_id=f"lesson_seg:{seg.id}",
        access_scope=bk.access_scope,
        is_personal=False,
        owner_user_id=user.id,
    )
    if res.get("video_url"):
        seg.avatar_video_url = res["video_url"]
        db.commit()
    return {"segment_id": seg.id, **res}


class ProgressBody(BaseModel):
    current_segment_index: int
    current_time_sec: float = 0.0
    status: str = "in_progress"


@router.post("/sessions/{lesson_id}/progress")
def save_lecture_progress(
    lesson_id: str,
    body: ProgressBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    lsn = db.query(SmartLesson).filter((SmartLesson.id == lesson_id) | (SmartLesson.slug == lesson_id)).first()
    if not lsn:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng.")
    bk = db.query(Book).filter(Book.id == lsn.book_id).first() if lsn.book_id else None
    if bk:
        ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
    sess = (
        db.query(LectureSession)
        .filter(LectureSession.user_id == user.id, LectureSession.lesson_id == lsn.id)
        .first()
    )
    if not sess:
        sess = LectureSession(
            user_id=user.id,
            lesson_id=lsn.id,
            current_segment_index=body.current_segment_index,
            current_time_sec=body.current_time_sec,
            status=body.status,
        )
        db.add(sess)
    else:
        sess.current_segment_index = body.current_segment_index
        sess.current_time_sec = body.current_time_sec
        sess.status = body.status
        sess.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"saved": True, "lesson_id": lsn.id, "current_segment_index": sess.current_segment_index}


@router.get("/simulations/manifests")
def list_simulation_manifests(
    _ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", *EDITOR_ROLES)),
    db: Session = Depends(get_db),
):
    ensure_default_lessons_and_manifests(db)
    rows = db.query(SimulationManifest).all()
    return {
        "total": len(rows),
        "items": [
            {
                "id": r.id,
                "simulation_id": r.simulation_id,
                "model_url": r.model_url,
                "video_url": r.video_url,
                "quality_tier": r.quality_tier,
                "review_status": r.review_status,
                "audit_notes": r.audit_notes,
            }
            for r in rows
        ],
    }
