"""SmartBook Virtual Lab: Level 1/2/3 simulations & verified Calculation Plugin API."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import ensure_book_access, get_current_user_optional, is_privileged_editor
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


@router.get("/simulations")
def list_simulations(
    book_id: str | None = None,
    chapter_number: int | None = None,
    include_unpublished: bool = False,
    ctx: tuple[Any, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    _, roles = ctx
    editor = is_privileged_editor(roles)
    q = db.query(Simulation)
    if book_id:
        q = q.filter(Simulation.book_id == book_id)
    if chapter_number is not None:
        q = q.filter(Simulation.chapter_number == chapter_number)
    if not (include_unpublished and editor):
        q = q.filter(Simulation.status.in_(["approved", "published"]))
    rows = q.order_by(Simulation.chapter_number, Simulation.slug).all()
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
            for s in rows
        ]
    }


@router.get("/simulations/{slug}")
def get_simulation_detail(
    slug: str,
    ctx: tuple[Any, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    _, roles = ctx
    s = db.query(Simulation).filter((Simulation.slug == slug) | (Simulation.id == slug)).first()
    if not s:
        raise HTTPException(status_code=404, detail="Không tìm thấy mô phỏng.")
    if s.status not in {"approved", "published"} and not is_privileged_editor(roles):
        raise HTTPException(status_code=403, detail="Mô phỏng này đang ở trạng thái nháp hoặc chờ kiểm duyệt.")
    if s.book_id:
        bk = db.query(Book).filter(Book.id == s.book_id).first()
        if bk and bk.access_scope in {"course", "restricted"}:
            ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
    return {
        "id": s.id,
        "slug": s.slug,
        "title": s.title,
        "book_id": s.book_id,
        "chapter_number": s.chapter_number,
        "simulation_level": s.simulation_level,
        "level_badge": s.level_badge,
        "domain": s.domain,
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
