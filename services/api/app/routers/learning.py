"""SmartBook AI Learning, Glossary, Mind Maps, Review Questions, Practice, Notes, and Progress."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import ensure_book_access, get_current_user_optional, get_current_user_required, require_roles
from ..database import get_db
from ..models import (
    Annotation,
    Book,
    BookVersion,
    Bookmark,
    CaseStudy,
    Chapter,
    ConceptMap,
    GlossaryTerm,
    PracticeQuestion,
    ReadingProgress,
    ReviewQuestion,
    StudentResponse,
    SystemSetting,
    User,
    UserMindMap,
)
from services.knowledge_engine.assistant import answer_learning_query
from services.knowledge_engine.exam_engine import (
    build_mind_map_draft,
    evaluate_oral_exam_answer,
    generate_exam_items,
    generate_oral_exam_prompt,
    layout_mind_map_nodes,
)


router = APIRouter(prefix="/learning", tags=["learning"])


@router.get("/books/{book_id}/glossary")
def get_glossary(
    book_id: str,
    q: str | None = None,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    terms = db.query(GlossaryTerm).filter(GlossaryTerm.book_id == book.id).order_by(GlossaryTerm.term_vi).all()
    out = []
    for t in terms:
        if q and q.lower() not in f"{t.term_vi} {t.term_en or ''} {t.definition_vi}".lower():
            continue
        out.append({
            "id": t.id,
            "term_vi": t.term_vi,
            "term_en": t.term_en,
            "definition_vi": t.definition_vi,
            "simple_explanation": t.simple_explanation,
            "source_ref": t.source_ref,
            "pdf_page_index": t.pdf_page_index,
            "status": t.status,
        })
    return {"items": out}


@router.get("/books/{book_id}/concept-maps")
def get_concept_maps(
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
    rows = db.query(ConceptMap, Chapter).outerjoin(Chapter, ConceptMap.chapter_id == Chapter.id).filter(ConceptMap.book_version_id == ver.id).order_by(Chapter.chapter_number).all()
    items = []
    for cm, ch in rows:
        norm_nodes = []
        for nd in (cm.nodes_json or []):
            nd_copy = dict(nd)
            pg = nd_copy.get("pdf_page_index") or nd_copy.get("page")
            if pg:
                nd_copy["page"] = pg
                nd_copy["pdf_page_index"] = pg
            norm_nodes.append(nd_copy)
        items.append({
            "id": cm.id,
            "chapter_number": ch.chapter_number if ch else None,
            "title": cm.title,
            "nodes": norm_nodes,
            "edges": cm.edges_json or [],
            "status": cm.status,
            "is_system": True,
        })
    return {"items": items}


@router.get("/books/{book_id}/review-questions")
def get_review_questions(
    book_id: str,
    chapter_number: int | None = None,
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
    q = db.query(ReviewQuestion, Chapter).join(Chapter, ReviewQuestion.chapter_id == Chapter.id).filter(ReviewQuestion.book_version_id == ver.id)
    if chapter_number is not None:
        q = q.filter(Chapter.chapter_number == chapter_number)
    rows = q.order_by(Chapter.chapter_number, ReviewQuestion.order_in_chapter).all()
    return {
        "items": [
            {
                "id": rq.id,
                "chapter_number": ch.chapter_number,
                "chapter_title": ch.title,
                "order_in_chapter": rq.order_in_chapter,
                "question_text": rq.question_text,
                "pdf_page_index": rq.pdf_page_index,
                "printed_page_number": rq.printed_page_number,
                "hints": {
                    "level_1": rq.hints_level1,
                    "level_2": rq.hints_level2,
                    "level_3": rq.hints_level3,
                },
                "review_status": rq.review_status,
            }
            for rq, ch in rows
        ]
    }


@router.get("/books/{book_id}/case-studies")
def get_case_studies(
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
    rows = db.query(CaseStudy).filter(CaseStudy.book_version_id == ver.id).all()
    return {
        "items": [
            {
                "id": cs.id,
                "chapter_number": cs.chapter_number,
                "title": cs.title,
                "original_prompt": cs.original_prompt,
                "pdf_page_index": cs.pdf_page_index,
                "printed_page_number": cs.printed_page_number,
                "site_parameters": cs.site_parameters_json,
                "options_catalog": cs.options_catalog_json,
                "missing_survey_items": cs.missing_survey_items_json,
                "safety_disclaimer": cs.safety_disclaimer,
            }
            for cs in rows
        ]
    }


class StudentResponseBody(BaseModel):
    target_type: str  # review_question | case_study
    target_id: str
    draft_text: str = ""
    diagram_data_url: str | None = None
    selected_options: dict[str, Any] = Field(default_factory=dict)
    is_submitted: bool = False


def _evaluate_student_draft(text: str, selected_options: dict[str, Any], target_type: str) -> dict[str, Any]:
    words = [w for w in text.strip().split() if w]
    wc = len(words)
    low = text.lower()
    criteria_met = []
    missing = []
    if wc >= 25:
        criteria_met.append("Bài làm có lập luận chi tiết ban đầu.")
    else:
        missing.append("Nội dung còn ngắn (< 25 từ); cần trình bày rõ nguyên lý và luận cứ kỹ thuật.")
    keywords_tech = ["địa chất", "mực nước", "ổn định", "thiết bị", "kiểm tra", "nguyên lý", "nguyên nhân", "biện pháp", "lún", "thấm"]
    hit_kw = [k for k in keywords_tech if k in low]
    if len(hit_kw) >= 2:
        criteria_met.append(f"Đã sử dụng thuật ngữ chuyên ngành phù hợp ({', '.join(hit_kw[:4])}).")
    else:
        missing.append("Cần bổ sung thuật ngữ chuyên ngành (ví dụ: điều kiện địa chất, mực nước ngầm, nguyên lý làm việc, kiểm tra nghiệm thu).")
    if target_type == "case_study":
        if selected_options.get("missing_data_checked"):
            criteria_met.append("Đã nhận diện các dữ liệu khảo sát địa chất – thủy văn còn thiếu trước khi kết luận an toàn.")
        else:
            missing.append("Chưa rà soát các thông số khảo sát còn thiếu (cấp đất chi tiết, mực nước áp lực, khoảng cách tới nhà dân, chuyển vị cho phép).")
    return {
        "word_count": wc,
        "completeness_label": "Đạt mức độ khá" if not missing else "Cần bổ sung thêm luận cứ",
        "strengths": criteria_met,
        "gaps_to_improve": missing,
        "note": "Phản hồi theo tiêu chí hỗ trợ tư duy; không thay thế đánh giá của giảng viên.",
    }


@router.post("/responses")
def save_student_response(
    body: StudentResponseBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    latest = (
        db.query(StudentResponse)
        .filter(StudentResponse.user_id == user.id, StudentResponse.target_type == body.target_type, StudentResponse.target_id == body.target_id)
        .order_by(StudentResponse.version_number.desc())
        .first()
    )
    next_ver = (latest.version_number + 1) if latest else 1
    feedback = _evaluate_student_draft(body.draft_text, body.selected_options, body.target_type)
    rec = StudentResponse(
        user_id=user.id,
        target_type=body.target_type,
        target_id=body.target_id,
        draft_text=body.draft_text,
        diagram_data_url=body.diagram_data_url,
        selected_options_json=body.selected_options,
        feedback_json=feedback,
        version_number=next_ver,
        is_submitted=body.is_submitted,
    )
    db.add(rec)
    db.commit()
    return {
        "id": rec.id,
        "version_number": rec.version_number,
        "is_submitted": rec.is_submitted,
        "feedback": feedback,
        "updated_at": rec.updated_at.isoformat(),
    }


@router.get("/responses")
def list_my_responses(
    target_type: str | None = None,
    target_id: str | None = None,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    q = db.query(StudentResponse).filter(StudentResponse.user_id == user.id)
    if target_type:
        q = q.filter(StudentResponse.target_type == target_type)
    if target_id:
        q = q.filter(StudentResponse.target_id == target_id)
    rows = q.order_by(StudentResponse.updated_at.desc()).all()
    return {
        "items": [
            {
                "id": r.id,
                "target_type": r.target_type,
                "target_id": r.target_id,
                "draft_text": r.draft_text,
                "diagram_data_url": r.diagram_data_url,
                "selected_options": r.selected_options_json,
                "feedback": r.feedback_json,
                "version_number": r.version_number,
                "is_submitted": r.is_submitted,
                "updated_at": r.updated_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/books/{book_id}/practice-questions")
def get_practice_questions(
    book_id: str,
    chapter_number: int | None = None,
    question_type: str | None = None,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    q = db.query(PracticeQuestion).filter(PracticeQuestion.book_id == book.id)
    if chapter_number is not None:
        q = q.filter(PracticeQuestion.chapter_number == chapter_number)
    if question_type:
        q = q.filter(PracticeQuestion.question_type == question_type)
    rows = q.all()
    return {
        "items": [
            {
                "id": pq.id,
                "chapter_number": pq.chapter_number,
                "question_type": pq.question_type,
                "prompt": pq.prompt,
                "options": pq.options_json,
                "source_ref": pq.source_ref,
                "is_ai_generated": pq.is_ai_generated,
                "show_answer_in_practice": pq.show_answer_in_practice,
                "status": pq.status,
            }
            for pq in rows
        ]
    }


class CheckPracticeBody(BaseModel):
    answer: Any


@router.post("/practice-questions/{question_id}/check")
def check_practice_answer(question_id: str, body: CheckPracticeBody, db: Session = Depends(get_db)):
    pq = db.query(PracticeQuestion).filter(PracticeQuestion.id == question_id).first()
    if not pq:
        raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi luyện tập.")
    expected = pq.correct_answer_json.get("answer")
    is_correct = body.answer == expected
    return {
        "correct": is_correct,
        "correct_answer": expected if pq.show_answer_in_practice else None,
        "explanation": pq.explanation if pq.show_answer_in_practice else "Đáp án đang được giảng viên ẩn cho bài tập này.",
        "source_ref": pq.source_ref,
    }


class AssistantQueryBody(BaseModel):
    book_id: str
    query: str = Field(..., min_length=1)
    chapter_number: int | None = None
    pdf_page_index: int | None = None
    selected_text: str | None = None
    learning_mode: str = "visual"


@router.post("/assistant/query")
def query_assistant(
    body: AssistantQueryBody,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    setting = db.query(SystemSetting).filter(SystemSetting.key == "branding_config").first()
    ai_cfg = setting.value_json if setting and isinstance(setting.value_json, dict) else None
    return answer_learning_query(
        db=db,
        book_id=body.book_id,
        query=body.query,
        chapter_number=body.chapter_number,
        pdf_page_index=body.pdf_page_index,
        selected_text=body.selected_text,
        learning_mode=body.learning_mode,
        has_user=user is not None,
        ai_runtime_config=ai_cfg,
    )


# --- Personal Study Notebook: Bookmarks, Annotations, Progress ---

class BookmarkBody(BaseModel):
    book_version_id: str
    pdf_page_index: int = Field(..., ge=1)
    printed_page_number: int | None = None
    label: str | None = None


@router.get("/bookmarks")
def list_bookmarks(
    book_version_id: str | None = None,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    q = db.query(Bookmark).filter(Bookmark.user_id == user.id)
    if book_version_id:
        q = q.filter(Bookmark.book_version_id == book_version_id)
    rows = q.order_by(Bookmark.pdf_page_index).all()
    return {"items": [{"id": b.id, "book_version_id": b.book_version_id, "pdf_page_index": b.pdf_page_index, "printed_page_number": b.printed_page_number, "label": b.label} for b in rows]}


@router.post("/bookmarks", status_code=201)
def add_bookmark(
    body: BookmarkBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    bm = Bookmark(user_id=user.id, book_version_id=body.book_version_id, pdf_page_index=body.pdf_page_index, printed_page_number=body.printed_page_number, label=body.label or f"Trang PDF {body.pdf_page_index}")
    db.add(bm)
    db.commit()
    return {"id": bm.id, "pdf_page_index": bm.pdf_page_index, "label": bm.label}


@router.delete("/bookmarks/{bookmark_id}")
def delete_bookmark(
    bookmark_id: str,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    bm = db.query(Bookmark).filter(Bookmark.id == bookmark_id, Bookmark.user_id == user.id).first()
    if not bm:
        raise HTTPException(status_code=404, detail="Không tìm thấy đánh dấu trang.")
    db.delete(bm)
    db.commit()
    return {"deleted": True}


class AnnotationBody(BaseModel):
    book_version_id: str
    pdf_page_index: int = Field(..., ge=1)
    printed_page_number: int | None = None
    selected_text: str | None = None
    note_text: str = Field(..., min_length=1)
    color: str = "#FEF08A"
    bbox: list[float] | None = None


@router.get("/annotations")
def list_annotations(
    book_version_id: str | None = None,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    q = db.query(Annotation).filter(Annotation.user_id == user.id)
    if book_version_id:
        q = q.filter(Annotation.book_version_id == book_version_id)
    rows = q.order_by(Annotation.updated_at.desc()).all()
    return {
        "items": [
            {
                "id": a.id,
                "book_version_id": a.book_version_id,
                "pdf_page_index": a.pdf_page_index,
                "printed_page_number": a.printed_page_number,
                "selected_text": a.selected_text,
                "note_text": a.note_text,
                "color": a.color,
                "bbox": a.bbox_json,
                "updated_at": a.updated_at.isoformat(),
            }
            for a in rows
        ]
    }


@router.post("/annotations", status_code=201)
def create_annotation(
    body: AnnotationBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    ann = Annotation(
        user_id=user.id,
        book_version_id=body.book_version_id,
        pdf_page_index=body.pdf_page_index,
        printed_page_number=body.printed_page_number,
        selected_text=body.selected_text,
        note_text=body.note_text,
        color=body.color,
        bbox_json=body.bbox,
    )
    db.add(ann)
    db.commit()
    return {"id": ann.id, "pdf_page_index": ann.pdf_page_index, "note_text": ann.note_text}


@router.delete("/annotations/{annotation_id}")
def delete_annotation(
    annotation_id: str,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    ann = db.query(Annotation).filter(Annotation.id == annotation_id, Annotation.user_id == user.id).first()
    if not ann:
        raise HTTPException(status_code=404, detail="Không tìm thấy ghi chú.")
    db.delete(ann)
    db.commit()
    return {"deleted": True}


class ProgressBody(BaseModel):
    book_version_id: str
    last_pdf_page: int = Field(..., ge=1)
    mastered_section_code: str | None = None


@router.put("/progress")
def update_reading_progress(
    body: ProgressBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    ver = db.query(BookVersion).filter(BookVersion.id == body.book_version_id).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên bản sách.")
    rp = db.query(ReadingProgress).filter(ReadingProgress.user_id == user.id, ReadingProgress.book_version_id == ver.id).first()
    if not rp:
        rp = ReadingProgress(user_id=user.id, book_version_id=ver.id, last_pdf_page=body.last_pdf_page, pages_visited_json=[body.last_pdf_page])
        db.add(rp)
    else:
        rp.last_pdf_page = body.last_pdf_page
        visited = set(rp.pages_visited_json or [])
        visited.add(body.last_pdf_page)
        rp.pages_visited_json = sorted(visited)
    if body.mastered_section_code:
        mastered = set(rp.mastered_sections_json or [])
        mastered.add(body.mastered_section_code)
        rp.mastered_sections_json = sorted(mastered)
    total_pages = max(ver.total_pdf_pages, 1)
    rp.completion_pct = round(min(100.0, (len(rp.pages_visited_json) / total_pages) * 100.0), 1)
    db.commit()
    return {
        "book_version_id": ver.id,
        "last_pdf_page": rp.last_pdf_page,
        "pages_visited_count": len(rp.pages_visited_json),
        "completion_pct": rp.completion_pct,
    }


@router.get("/analytics/me")
def get_my_analytics(
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    progresses = db.query(ReadingProgress).filter(ReadingProgress.user_id == user.id).all()
    bookmarks_cnt = db.query(Bookmark).filter(Bookmark.user_id == user.id).count()
    annotations_cnt = db.query(Annotation).filter(Annotation.user_id == user.id).count()
    responses = db.query(StudentResponse).filter(StudentResponse.user_id == user.id).all()
    return {
        "reading_progress": [
            {
                "book_version_id": p.book_version_id,
                "last_pdf_page": p.last_pdf_page,
                "pages_visited": p.pages_visited_json,
                "mastered_sections": p.mastered_sections_json,
                "completion_pct": p.completion_pct,
            }
            for p in progresses
        ],
        "bookmarks_count": bookmarks_cnt,
        "annotations_count": annotations_cnt,
        "questions_answered_count": len({r.target_id for r in responses}),
        "mindmaps_created_count": db.query(UserMindMap).filter(UserMindMap.user_id == user.id).count(),
    }


# --- Interactive Mind Map Auto-Generator & User Mind Map CRUD ---

class GenerateMindMapBody(BaseModel):
    chapter_number: int = 1
    max_depth: int = Field(default=2, ge=1, le=3)
    with_terms: bool = True
    with_simulations: bool = True
    topic_keyword: str | None = None
    layout: str = "mindmap"  # mindmap | tree


@router.post("/books/{book_id}/mindmaps/generate")
def generate_mindmap_endpoint(
    book_id: str,
    body: GenerateMindMapBody,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    draft = build_mind_map_draft(
        db=db,
        book_id=book.id,
        chapter_number=body.chapter_number,
        max_depth=body.max_depth,
        with_terms=body.with_terms,
        with_simulations=body.with_simulations,
        topic_keyword=body.topic_keyword,
        layout=body.layout,
    )
    return draft


class RelayoutMindMapBody(BaseModel):
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]
    layout: str = "mindmap"


@router.post("/mindmaps/relayout")
def relayout_mindmap_endpoint(body: RelayoutMindMapBody):
    return {"nodes": layout_mind_map_nodes(body.nodes, body.edges, layout=body.layout)}


class UserMindMapSaveBody(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    chapter_number: int | None = None
    nodes: list[dict[str, Any]] = Field(default_factory=list)
    edges: list[dict[str, Any]] = Field(default_factory=list)


@router.get("/books/{book_id}/user-mindmaps")
def list_user_mindmaps(
    book_id: str,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        return {"items": []}
    rows = (
        db.query(UserMindMap)
        .filter(UserMindMap.user_id == user.id, UserMindMap.book_version_id == ver.id)
        .order_by(UserMindMap.updated_at.desc())
        .all()
    )
    return {
        "items": [
            {
                "id": m.id,
                "title": m.title,
                "chapter_number": m.chapter_number,
                "nodes": m.nodes_json or [],
                "edges": m.edges_json or [],
                "is_system": False,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None,
            }
            for m in rows
        ]
    }


@router.post("/books/{book_id}/user-mindmaps", status_code=201)
def create_user_mindmap(
    book_id: str,
    body: UserMindMapSaveBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not ver:
        raise HTTPException(status_code=400, detail="Giáo trình chưa có phiên bản.")
    rec = UserMindMap(
        user_id=user.id,
        book_version_id=ver.id,
        chapter_number=body.chapter_number,
        title=body.title.strip(),
        nodes_json=body.nodes,
        edges_json=body.edges,
    )
    db.add(rec)
    db.commit()
    return {
        "id": rec.id,
        "title": rec.title,
        "chapter_number": rec.chapter_number,
        "nodes": rec.nodes_json,
        "edges": rec.edges_json,
        "is_system": False,
    }


@router.put("/user-mindmaps/{map_id}")
def update_user_mindmap(
    map_id: str,
    body: UserMindMapSaveBody,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    rec = db.query(UserMindMap).filter(UserMindMap.id == map_id, UserMindMap.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Không tìm thấy sơ đồ tư duy cá nhân.")
    rec.title = body.title.strip()
    rec.chapter_number = body.chapter_number
    rec.nodes_json = body.nodes
    rec.edges_json = body.edges
    db.commit()
    return {
        "id": rec.id,
        "title": rec.title,
        "chapter_number": rec.chapter_number,
        "nodes": rec.nodes_json,
        "edges": rec.edges_json,
        "is_system": False,
    }


@router.delete("/user-mindmaps/{map_id}")
def delete_user_mindmap(
    map_id: str,
    ctx: tuple[User, list[str]] = Depends(get_current_user_required),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    rec = db.query(UserMindMap).filter(UserMindMap.id == map_id, UserMindMap.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Không tìm thấy sơ đồ tư duy cá nhân.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}


# --- AI Exam-Prep Coach: Mock Quiz Generator & Interactive Viva/Oral Trainer ---

class ExamQuizGenBody(BaseModel):
    chapter_number: int | None = None
    count: int = Field(default=10, ge=3, le=25)


@router.post("/books/{book_id}/exam-coach/generate-quiz")
def generate_exam_coach_quiz(
    book_id: str,
    body: ExamQuizGenBody,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    items = generate_exam_items(db, book_id=book.id, chapter_number=body.chapter_number, count=body.count)
    return {
        "book_id": book.id,
        "chapter_number": body.chapter_number,
        "count": len(items),
        "disclaimer": "Đề tự luyện ôn thi sinh từ thuật ngữ và câu nguyên văn trong giáo trình (tách biệt với 44 câu hỏi ôn tập cuối chương).",
        "items": items,
    }


class OralPromptBody(BaseModel):
    chapter_number: int | None = None


@router.post("/books/{book_id}/exam-coach/oral-prompt")
def create_oral_exam_prompt(
    book_id: str,
    body: OralPromptBody,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    return generate_oral_exam_prompt(db, book_id=book.id, chapter_number=body.chapter_number)


class OralEvaluateBody(BaseModel):
    topic_title: str
    chapter_number: int = 1
    source_page: int = 1
    key_terms: list[str] = Field(default_factory=list)
    student_answer: str = Field(..., min_length=1)


@router.post("/books/{book_id}/exam-coach/oral-evaluate")
def evaluate_oral_exam_endpoint(
    book_id: str,
    body: OralEvaluateBody,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    book = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
    ensure_book_access(book.access_scope, ctx, db=db, book_obj=book)
    return evaluate_oral_exam_answer(
        db=db,
        book_id=book.id,
        topic_title=body.topic_title,
        chapter_number=body.chapter_number,
        source_page=body.source_page,
        key_terms=body.key_terms,
        student_answer=body.student_answer,
    )
