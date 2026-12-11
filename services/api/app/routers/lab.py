"""SmartBook Virtual Lab: Level 1/2/3 simulations & verified Calculation Plugin API."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import ensure_book_access, get_current_user_optional, has_scoped_book_role, has_system_admin_scope
from ..calculations import (
    CalculationInputError,
    execute_calculation,
    list_calculation_modules,
    verify_all_calculation_tests,
)
from ..database import get_db
from ..models import Book, Simulation
from ..youtube_refs import get_youtube_refs_for_simulation


router = APIRouter(prefix="/lab", tags=["virtual-lab"])


@router.get("/calculations")
def get_calculations():
    return {"items": list_calculation_modules()}


@router.post("/calculations/{module_id}/run")
def run_calculation(module_id: str, inputs: dict[str, Any]):
    try:
        return execute_calculation(module_id, inputs)
    except CalculationInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/calculations/verify")
def verify_calculations():
    results = verify_all_calculation_tests()
    return {"all_passed": all(r["pass"] for r in results), "results": results}


def _can_view_simulation(
    s: Simulation,
    bk: Book | None,
    ctx: tuple[Any, list[str]],
    db: Session,
    include_unpublished: bool,
) -> bool:
    user, roles = ctx
    is_admin = has_system_admin_scope(db, user, bk)
    is_scoped_ed = is_admin or (bk is not None and has_scoped_book_role(db, user, roles, bk))
    if s.status not in {"approved", "published"}:
        if not (include_unpublished and is_scoped_ed):
            return False

    sim_scope = getattr(s, "access_scope", None) or "authenticated"
    if bk is not None and bk.access_scope in {"course", "restricted"}:
        eff_scope = bk.access_scope
    else:
        eff_scope = sim_scope

    if eff_scope == "public":
        return True
    if user is None:
        return False
    if is_scoped_ed:
        return True
    if bk is None:
        return eff_scope == "authenticated"
    try:
        ensure_book_access(eff_scope, ctx, db=db, book_obj=bk)
        return True
    except HTTPException:
        return False


@router.get("/simulations")
def list_simulations(
    book_id: str | None = None,
    chapter_number: int | None = None,
    include_unpublished: bool = False,
    ctx: tuple[Any, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    q = db.query(Simulation)
    if book_id:
        bk_filter = db.query(Book).filter((Book.id == book_id) | (Book.slug == book_id)).first()
        if not bk_filter:
            raise HTTPException(status_code=404, detail="Không tìm thấy giáo trình.")
        ensure_book_access(bk_filter.access_scope, ctx, db=db, book_obj=bk_filter)
        q = q.filter(Simulation.book_id == bk_filter.id)
    if chapter_number is not None:
        q = q.filter(Simulation.chapter_number == chapter_number)
    rows = q.order_by(Simulation.chapter_number, Simulation.slug).all()
    books_by_id = {b.id: b for b in db.query(Book).all()}
    visible = [
        s for s in rows
        if _can_view_simulation(s, books_by_id.get(s.book_id) if s.book_id else None, ctx, db, include_unpublished)
    ]
    return {
        "items": [
            {
                "id": s.id,
                "slug": s.slug,
                "title": s.title,
                "book_id": s.book_id,
                "chapter_number": s.chapter_number,
                "simulation_level": s.simulation_level,
                "level_badge": s.level_badge,
                "domain": s.domain,
                "access_scope": getattr(s, "access_scope", "authenticated"),
                "description": s.description,
                "glb_url": s.glb_url,
                "video_url": s.video_url,
                "captions_vtt_url": s.captions_vtt_url,
                "thumbnail_url": s.thumbnail_url,
                "steps": s.steps_json,
                "parameters": s.parameters_json,
                "incident_scenarios": s.incident_scenarios_json,
                "simplification_note": s.simplification_note,
                "source_ref": s.source_ref,
                "status": s.status,
                "expert_verified": bool(getattr(s, "expert_verified", False)),
                "youtube_refs": get_youtube_refs_for_simulation(s.slug, s.chapter_number),
            }
            for s in visible
        ]
    }


@router.get("/simulations/{slug}")
def get_simulation_detail(
    slug: str,
    ctx: tuple[Any, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    user, roles = ctx
    s = db.query(Simulation).filter((Simulation.slug == slug) | (Simulation.id == slug)).first()
    if not s:
        raise HTTPException(status_code=404, detail="Không tìm thấy mô phỏng.")
    bk = db.query(Book).filter(Book.id == s.book_id).first() if s.book_id else None
    is_scoped_ed = has_system_admin_scope(db, user, bk) or (bk is not None and has_scoped_book_role(db, user, roles, bk))
    if s.status not in {"approved", "published"} and not is_scoped_ed:
        raise HTTPException(status_code=403, detail="Mô phỏng này đang ở trạng thái nháp hoặc chờ kiểm duyệt.")
    sim_scope = getattr(s, "access_scope", None) or "authenticated"
    eff_scope = bk.access_scope if (bk is not None and bk.access_scope in {"course", "restricted"}) else sim_scope
    if eff_scope != "public":
        if user is None:
            raise HTTPException(status_code=401, detail="Mô phỏng này yêu cầu đăng nhập.")
        if bk is not None:
            ensure_book_access(eff_scope, ctx, db=db, book_obj=bk)
        elif eff_scope in {"course", "restricted"} and not is_scoped_ed:
            raise HTTPException(status_code=403, detail="Mô phỏng này giới hạn quyền truy cập.")
    return {
        "id": s.id,
        "slug": s.slug,
        "title": s.title,
        "book_id": s.book_id,
        "chapter_number": s.chapter_number,
        "simulation_level": s.simulation_level,
        "level_badge": s.level_badge,
        "domain": s.domain,
        "access_scope": sim_scope,
        "description": s.description,
        "glb_url": s.glb_url,
        "video_url": s.video_url,
        "captions_vtt_url": s.captions_vtt_url,
        "thumbnail_url": s.thumbnail_url,
        "steps": s.steps_json,
        "parameters": s.parameters_json,
        "incident_scenarios": s.incident_scenarios_json,
        "simplification_note": s.simplification_note,
        "source_ref": s.source_ref,
        "status": s.status,
        "youtube_refs": get_youtube_refs_for_simulation(s.slug, s.chapter_number),
    }
