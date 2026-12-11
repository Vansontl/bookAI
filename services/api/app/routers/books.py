"""SmartBook Library & Reader endpoints (multi-textbook, PDF streaming, page search, coverage)."""
from __future__ import annotations

import io
from pathlib import Path
import re
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
import openpyxl
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import ensure_book_access, get_current_user_optional, has_scoped_book_role
from ..config import ROOT_DIR, settings
from ..database import get_db
from ..tts_service import (
    VOICE_PROFILES,
    TTSUnavailableError,
    estimate_chunks_without_timing,
    get_page_audio_paths,
    get_snippet_audio_paths,
    normalize_text_for_tts,
    read_cached_audio_meta,
    synthesize_cached_audio,
)
from ..models import (
    AuthorReviewFlag,
    Book,
    BookVersion,
    Chapter,
    Course,
    CourseBook,
    CoverageItem,
    Equation,
    Figure,
    Hotspot,
    Page,
    ReadingProgress,
    Resource,
    ResourceLink,
    ReviewQuestion,
    Section,
    Simulation,
    SourceFile,
    TableCatalog,
    TextBlock,
    User,
)
from services.knowledge_engine.assistant import search_book_content


router = APIRouter(prefix="/books", tags=["books"])


@router.get("")
def list_books(
    q: str | None = None,
    domain: str | None = None,
    course_id: str | None = None,
    group: str | None = None,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    books_q = db.query(Book)
    if user is None:
        books_q = books_q.filter(Book.access_scope.in_(["public", "authenticated", "course"]))
    if domain:
        books_q = books_q.filter(Book.domain == domain)
    if course_id:
        books_q = books_q.join(CourseBook, CourseBook.book_id == Book.id).filter(CourseBook.course_id == course_id)

    books = books_q.order_by(Book.created_at.asc()).all()
    results = []
    for b in books:
        is_editor = has_scoped_book_role(db, user, roles, b)
        if b.access_scope == "restricted" and not is_editor:
            try:
                ensure_book_access(b.access_scope, ctx, db=db, book_obj=b)
            except HTTPException:
                continue
        elif b.access_scope == "course" and user is not None and not is_editor:
            try:
                ensure_book_access(b.access_scope, ctx, db=db, book_obj=b)
            except HTTPException:
                continue
        if q:
            q_low = q.lower()
            hay = f"{b.title} {b.subtitle or ''} {b.description or ''} {' '.join(b.authors_json or [])}".lower()
            if q_low not in hay:
                continue
        ver = db.query(BookVersion).filter(BookVersion.book_id == b.id, BookVersion.is_current.is_(True)).first()
        if not ver:
            ver = db.query(BookVersion).filter(BookVersion.book_id == b.id).first()

        # Filter unpublished for guests/students unless allowed
        if b.status != "published" and not is_editor:
            continue

        courses = (
            db.query(Course)
            .join(CourseBook, CourseBook.course_id == Course.id)
            .filter(CourseBook.book_id == b.id)
            .all()
        )
        hotspot_cnt = db.query(func.count(Hotspot.id)).filter(Hotspot.book_version_id == ver.id).scalar() if ver else 0
        sim_cnt = db.query(func.count(Simulation.id)).filter(Simulation.book_id == b.id).scalar()
        video_cnt = db.query(func.count(Simulation.id)).filter(Simulation.book_id == b.id, Simulation.video_url.isnot(None)).scalar()

        progress_pct = 0.0
        last_page = 1
        if user and ver:
            rp = (
                db.query(ReadingProgress)
                .filter(ReadingProgress.user_id == user.id, ReadingProgress.book_version_id == ver.id)
                .first()
            )
            if rp:
                progress_pct = rp.completion_pct
                last_page = rp.last_pdf_page

        if group == "reading" and not (0 < progress_pct < 100):
            continue
        if group == "completed" and progress_pct < 99:
            continue

        results.append({
            "id": b.id,
            "slug": b.slug,
            "title": b.title,
            "subtitle": b.subtitle,
            "domain": b.domain,
            "language": b.language,
            "authors": b.authors_json or [],
            "publisher_info": b.publisher_info_json or {},
            "description": b.description,
            "cover_image_url": b.cover_image_url,
            "cover_is_official": b.cover_is_official,
            "access_scope": b.access_scope,
            "requires_login": bool(user is None and b.access_scope != "public"),
            "status": b.status,
            "updated_at": b.updated_at.isoformat() if b.updated_at else None,
            "courses": [{"id": c.id, "code": c.course_code, "name": c.name} for c in courses],
            "current_version": {
                "id": ver.id,
                "version_label": ver.version_label,
                "total_pdf_pages": ver.total_pdf_pages,
                "total_chapters": ver.total_chapters,
                "status": ver.status,
            } if ver else None,
            "stats": {
                "hotspots": hotspot_cnt or 0,
                "simulations": sim_cnt or 0,
                "videos": video_cnt or 0,
            },
            "reading_progress": {
                "last_pdf_page": last_page,
                "completion_pct": progress_pct,
            },
        })
    return {"items": results, "total": len(results)}


@router.get("/{book_id}")
def get_book_detail(
    book_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    _, roles = ctx
    editor = has_scoped_book_role(db, ctx[0], roles, book)

    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        ver = db.query(BookVersion).filter(BookVersion.book_id == book.id).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Giáo trình chưa có dữ liệu phiên bản.")

    chapters = db.query(Chapter).filter(Chapter.book_version_id == ver.id).order_by(Chapter.chapter_number).all()
    ch_ids = [c.id for c in chapters]
    sections = db.query(Section).filter(Section.chapter_id.in_(ch_ids)).order_by(Section.sort_order).all() if ch_ids else []
    sections_by_ch: dict[str, list[dict[str, Any]]] = {}
    for s in sections:
        sections_by_ch.setdefault(s.chapter_id, []).append({
            "id": s.id,
            "code": s.code,
            "title": s.title,
            "level": s.level,
            "pdf_page_index": s.pdf_page_index,
            "printed_page_number": s.printed_page_number,
        })

    sources = db.query(SourceFile).filter(SourceFile.book_version_id == ver.id).order_by(SourceFile.chapter_number).all()
    sim_q = db.query(Simulation).filter(Simulation.book_id == book.id)
    if not editor:
        sim_q = sim_q.filter(Simulation.status.in_(["approved", "published"]))
    sims = sim_q.all()
    rq_count = db.query(func.count(ReviewQuestion.id)).filter(ReviewQuestion.book_version_id == ver.id).scalar()
    fig_count = db.query(func.count(Figure.id)).filter(Figure.book_version_id == ver.id).scalar()
    tbl_count = db.query(func.count(TableCatalog.id)).filter(TableCatalog.book_version_id == ver.id).scalar()
    eq_count = db.query(func.count(Equation.id)).filter(Equation.book_version_id == ver.id).scalar()
    flags_count = db.query(func.count(AuthorReviewFlag.id)).filter(AuthorReviewFlag.book_version_id == ver.id).scalar()

    user, _ = ctx
    progress = {"last_pdf_page": 1, "completion_pct": 0.0, "pages_visited": []}
    if user:
        rp = db.query(ReadingProgress).filter(ReadingProgress.user_id == user.id, ReadingProgress.book_version_id == ver.id).first()
        if rp:
            progress = {
                "last_pdf_page": rp.last_pdf_page,
                "completion_pct": rp.completion_pct,
                "pages_visited": rp.pages_visited_json or [],
            }

    return {
        "id": book.id,
        "slug": book.slug,
        "title": book.title,
        "subtitle": book.subtitle,
        "domain": book.domain,
        "language": book.language,
        "authors": book.authors_json or [],
        "publisher_info": book.publisher_info_json or {},
        "description": book.description,
        "learning_objectives": book.learning_objectives_json or [],
        "cover_image_url": book.cover_image_url,
        "cover_is_official": book.cover_is_official,
        "access_scope": book.access_scope,
        "license_type": book.license_type,
        "status": book.status,
        "version": {
            "id": ver.id,
            "version_label": ver.version_label,
            "status": ver.status,
            "total_pdf_pages": ver.total_pdf_pages,
            "total_chapters": ver.total_chapters,
            "approved_pdf_sha256": ver.approved_pdf_sha256,
            "printed_page_note": ver.printed_page_note,
            "pdf_url": f"/api/v1/books/{book.id}/pdf",
        },
        "chapters": [
            {
                "id": c.id,
                "chapter_number": c.chapter_number,
                "title": c.title,
                "summary": c.summary,
                "pdf_page_start": c.pdf_page_start,
                "pdf_page_end": c.pdf_page_end,
                "printed_page_start": c.printed_page_start,
                "printed_page_end": c.printed_page_end,
                "sections": sections_by_ch.get(c.id, []),
            }
            for c in chapters
        ],
        "source_files": [
            {
                "chapter_number": sf.chapter_number,
                "filename": sf.filename,
                "sha256_hash": sf.sha256_hash,
                "file_size_bytes": sf.file_size_bytes,
                "is_immutable": sf.is_immutable,
                "imported_at": sf.imported_at.isoformat() if sf.imported_at else None,
            }
            for sf in sources
        ],
        "simulations": [
            {
                "id": s.id,
                "slug": s.slug,
                "title": s.title,
                "chapter_number": s.chapter_number,
                "level_badge": s.level_badge,
                "glb_url": s.glb_url,
                "video_url": s.video_url,
                "thumbnail_url": s.thumbnail_url,
            }
            for s in sims
        ],
        "counts": {
            "review_questions": rq_count or 0,
            "figures": fig_count or 0,
            "tables": tbl_count or 0,
            "equations": eq_count or 0,
            "author_review_flags": flags_count or 0,
        },
        "reading_progress": progress,
    }


@router.get("/{book_id}/pdf")
def stream_book_pdf(
    book_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver or not ver.approved_pdf_path:
        raise HTTPException(status_code=404, detail="Giáo trình chưa có bản PDF.")
    pdf_abs = (ROOT_DIR / ver.approved_pdf_path).resolve()
    if not pdf_abs.exists():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp PDF trên hệ thống lưu trữ.")
    return FileResponse(str(pdf_abs), media_type="application/pdf", filename=f"{book.slug}.pdf")


@router.get("/{book_id}/pages")
def get_page_map(
    book_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        return {"pages": []}
    pages = db.query(Page).filter(Page.book_version_id == ver.id).order_by(Page.pdf_page_index).all()
    return {
        "book_version_id": ver.id,
        "pages": [
            {
                "id": p.id,
                "pdf_page_index": p.pdf_page_index,
                "printed_page_number": p.printed_page_number,
                "chapter_id": p.chapter_id,
                "width_pt": p.width_pt,
                "height_pt": p.height_pt,
            }
            for p in pages
        ],
    }


@router.get("/{book_id}/pages/{pdf_page_index}")
def get_page_bundle(
    book_id: str,
    pdf_page_index: int,
    include_draft_hotspots: bool = False,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Chưa có phiên bản.")
    page = db.query(Page).filter(Page.book_version_id == ver.id, Page.pdf_page_index == pdf_page_index).first()
    if not page:
        raise HTTPException(status_code=404, detail=f"Không tồn tại trang PDF {pdf_page_index}.")

    _, roles = ctx
    is_editor = has_scoped_book_role(db, ctx[0], roles, book)
    hs_q = db.query(Hotspot).filter(Hotspot.book_version_id == ver.id, Hotspot.pdf_page_index == pdf_page_index)
    if not (include_draft_hotspots and is_editor):
        hs_q = hs_q.filter(Hotspot.status.in_(["approved", "published"]))
    hotspots = hs_q.all()

    res_ids = []
    for h in hotspots:
        res_ids.extend(h.resource_ids_json or [])
    links = db.query(ResourceLink).filter(ResourceLink.book_version_id == ver.id, ResourceLink.pdf_page_index == pdf_page_index).all()
    for l in links:
        res_ids.append(l.resource_id)
    if res_ids:
        rq = db.query(Resource).filter(Resource.id.in_(list(set(res_ids))))
        if not (include_draft_hotspots and is_editor):
            rq = rq.filter(Resource.status.in_(["approved", "published"]))
        resources = rq.all()
    else:
        resources = []
    res_map = {
        r.id: {
            "id": r.id,
            "slug": r.slug,
            "title": r.title,
            "resource_type": r.resource_type,
            "category": r.category,
            "description": r.description,
            "body": r.body_json,
            "media_url": r.media_url,
            "source_citation": r.source_citation,
            "is_ai_generated": r.is_ai_generated,
            "ai_label": r.ai_label,
            "license_info": r.license_info,
            "status": r.status,
        }
        for r in resources
    }

    figures = db.query(Figure).filter(Figure.book_version_id == ver.id, Figure.pdf_page_index == pdf_page_index).all()
    tables = db.query(TableCatalog).filter(TableCatalog.book_version_id == ver.id, TableCatalog.pdf_page_index == pdf_page_index).all()
    equations = db.query(Equation).filter(Equation.book_version_id == ver.id, Equation.pdf_page_index == pdf_page_index).all()

    return {
        "page": {
            "id": page.id,
            "pdf_page_index": page.pdf_page_index,
            "printed_page_number": page.printed_page_number,
            "chapter_id": page.chapter_id,
            "text_excerpt": page.text_content[:1200],
            "text_content": page.text_content,
        },
        "hotspots": [
            {
                "id": h.id,
                "anchor_text": h.anchor_text,
                "x": h.x,
                "y": h.y,
                "w": h.w,
                "h": h.h,
                "polygon": h.polygon_json,
                "hotspot_type": h.hotspot_type,
                "resource_ids": h.resource_ids_json or [],
                "explanation": h.explanation,
                "source_ref": h.source_ref,
                "status": h.status,
                "expert_verified": bool(getattr(h, "expert_verified", False)),
            }
            for h in hotspots
        ],
        "resources": list(res_map.values()),
        "figures": [
            {
                "id": f.id,
                "figure_code": f.figure_code,
                "caption": f.caption,
                "image_paths": f.extracted_image_paths_json or [],
                "media_3d": next(
                    (
                        {
                            "simulation_slug": r["body"].get("simulation_slug"),
                            "asset_code": r["body"].get("asset_code"),
                            "glb_url": r["body"].get("glb_url"),
                            "scene_glb_url": r["body"].get("scene_glb_url"),
                            "asset_glb_url": r["body"].get("asset_glb_url"),
                        }
                        for r in res_map.values()
                        if (r.get("resource_type") == "figure")
                        and (f.figure_code in (r.get("title") or "") or f.caption[:24] in (r.get("title") or ""))
                        and r.get("body")
                    ),
                    {},
                ),
            }
            for f in figures
        ],
        "tables": [{"id": t.id, "table_code": t.table_code, "caption": t.caption, "preview_rows": t.preview_rows_json} for t in tables],
        "equations": [{"id": e.id, "equation_number": e.equation_number, "expression_latex": e.expression_latex, "calculation_module_id": e.calculation_module_id, "context_text": e.context_text} for e in equations],
    }


def _resolve_accessible_page(
    book_id: str,
    pdf_page_index: int,
    ctx: tuple[User | None, list[str]],
    db: Session,
) -> tuple[Book, BookVersion, Page]:
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Chưa có phiên bản.")
    page = db.query(Page).filter(Page.book_version_id == ver.id, Page.pdf_page_index == pdf_page_index).first()
    if not page:
        raise HTTPException(status_code=404, detail=f"Không tồn tại trang PDF {pdf_page_index}.")
    return book, ver, page


@router.get("/{book_id}/pages/{pdf_page_index}/audio-script")
def get_page_audio_script(
    book_id: str,
    pdf_page_index: int,
    voice: str = Query(default="female"),
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if voice not in VOICE_PROFILES:
        raise HTTPException(status_code=400, detail="Giọng đọc không hợp lệ (chỉ hỗ trợ female hoặc male).")
    book, ver, page = _resolve_accessible_page(book_id, pdf_page_index, ctx, db)
    normalized = normalize_text_for_tts(page.text_content, page.printed_page_number)
    mp3_path, meta_path = get_page_audio_paths(book.slug, ver.id, voice, pdf_page_index)
    cached_meta = read_cached_audio_meta(mp3_path, meta_path)
    chunks = (cached_meta or {}).get("chunks") or estimate_chunks_without_timing(normalized)
    duration_sec = (cached_meta or {}).get("duration_sec") or (chunks[-1]["end_sec"] if chunks else 0.0)
    return {
        "book_id": book.id,
        "book_slug": book.slug,
        "pdf_page_index": page.pdf_page_index,
        "printed_page_number": page.printed_page_number,
        "voice": voice,
        "voice_profiles": [
            {"key": k, "id": v["id"], "label": v["label"]}
            for k, v in VOICE_PROFILES.items()
        ],
        "cached": cached_meta is not None,
        "duration_sec": duration_sec,
        "normalized_text": (cached_meta or {}).get("normalized_text") or normalized,
        "chunks": chunks,
        "audio_url": f"/api/v1/books/{book.id}/pages/{page.pdf_page_index}/audio?voice={voice}",
    }


@router.get("/{book_id}/pages/{pdf_page_index}/audio")
async def stream_page_audio(
    book_id: str,
    pdf_page_index: int,
    voice: str = Query(default="female"),
    download: bool = Query(default=False),
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if voice not in VOICE_PROFILES:
        raise HTTPException(status_code=400, detail="Giọng đọc không hợp lệ (chỉ hỗ trợ female hoặc male).")
    book, ver, page = _resolve_accessible_page(book_id, pdf_page_index, ctx, db)
    normalized = normalize_text_for_tts(page.text_content, page.printed_page_number)
    mp3_path, meta_path = get_page_audio_paths(book.slug, ver.id, voice, pdf_page_index)
    try:
        mp3_file, _ = await synthesize_cached_audio(normalized, voice, mp3_path, meta_path)
    except TTSUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    headers = {"Cache-Control": "private, max-age=86400"}
    if download:
        return FileResponse(
            str(mp3_file),
            media_type="audio/mpeg",
            filename=f"{book.slug}_trang_{pdf_page_index}_{voice}.mp3",
            headers=headers,
        )
    return FileResponse(str(mp3_file), media_type="audio/mpeg", headers=headers)


class SnippetAudioRequest(BaseModel):
    text: str = Field(..., min_length=2, max_length=2500)
    voice: str = Field(default="female")


@router.post("/{book_id}/audio/synthesize-snippet")
async def synthesize_snippet_audio(
    book_id: str,
    payload: SnippetAudioRequest,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if payload.voice not in VOICE_PROFILES:
        raise HTTPException(status_code=400, detail="Giọng đọc không hợp lệ (chỉ hỗ trợ female hoặc male).")
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)

    normalized = normalize_text_for_tts(payload.text)
    mp3_path, meta_path = get_snippet_audio_paths(payload.voice, normalized)
    try:
        mp3_file, meta = await synthesize_cached_audio(normalized, payload.voice, mp3_path, meta_path)
    except TTSUnavailableError as exc:
        return {
            "fallback_mode": "browser_speech",
            "available": False,
            "detail": str(exc),
            "normalized_text": normalized,
            "chunks": estimate_chunks_without_timing(normalized),
            "audio_url": None,
        }

    digest = mp3_file.stem.replace("snip_", "")
    return {
        "fallback_mode": None,
        "available": True,
        "voice": payload.voice,
        "normalized_text": normalized,
        "duration_sec": meta.get("duration_sec", 0.0),
        "chunks": meta.get("chunks", []),
        "audio_url": f"/api/v1/books/{book.id}/audio/snippets/{payload.voice}/{digest}",
    }


@router.get("/{book_id}/audio/snippets/{voice}/{digest}")
def stream_snippet_audio(
    book_id: str,
    voice: str,
    digest: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if voice not in VOICE_PROFILES or not re.fullmatch(r"[a-f0-9]{24}", digest):
        raise HTTPException(status_code=400, detail="Tham số đoạn âm thanh không hợp lệ.")
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)

    snips_dir = (settings.storage_path / "audio" / "_snippets" / voice).resolve()
    target = (snips_dir / f"snip_{digest}.mp3").resolve()
    if not target.is_relative_to(snips_dir) or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi đoạn văn.")
    return FileResponse(str(target), media_type="audio/mpeg", headers={"Cache-Control": "private, max-age=86400"})


@router.get("/{book_id}/search")
def search_inside_book(
    book_id: str,
    q: str = Query(..., min_length=1),
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    user, _ = ctx
    return search_book_content(db, q, book_id=book.id, has_user=user is not None)


@router.get("/{book_id}/flags")
def get_author_review_flags(
    book_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        return {"items": []}
    flags = db.query(AuthorReviewFlag).filter(AuthorReviewFlag.book_version_id == ver.id).order_by(AuthorReviewFlag.chapter_number).all()
    return {
        "items": [
            {
                "id": fl.id,
                "chapter_number": fl.chapter_number,
                "flag_type": fl.flag_type,
                "location_ref": fl.location_ref,
                "original_snippet": fl.original_snippet,
                "recommendation": fl.recommendation,
                "resolution_status": fl.resolution_status,
            }
            for fl in flags
        ]
    }


@router.get("/{book_id}/coverage")
def get_coverage_matrix(
    book_id: str,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        return {"items": []}
    rows = (
        db.query(CoverageItem, Section, Chapter)
        .join(Section, CoverageItem.section_id == Section.id)
        .join(Chapter, Section.chapter_id == Chapter.id)
        .filter(CoverageItem.book_version_id == ver.id)
        .order_by(Chapter.chapter_number, Section.sort_order)
        .all()
    )
    return {
        "items": [
            {
                "id": ci.id,
                "chapter_number": ch.chapter_number,
                "section_code": sec.code,
                "section_title": sec.title,
                "pdf_page_index": sec.pdf_page_index,
                "printed_page_number": sec.printed_page_number,
                "analyzed_status": ci.analyzed_status,
                "explanation_status": ci.explanation_status,
                "figure_status": ci.figure_status,
                "video_status": ci.video_status,
                "model3d_status": ci.model3d_status,
                "question_status": ci.question_status,
                "lab_status": ci.lab_status,
                "review_status": ci.review_status,
            }
            for ci, sec, ch in rows
        ]
    }
