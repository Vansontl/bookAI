"""SmartBook 3D Factory endpoints: Asset Library, SceneSpec validation, Render Jobs."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import jsonschema
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..auth import require_book_editor, require_roles
from ..config import ROOT_DIR
from ..database import get_db
from ..models import AssetLibraryItem, AuditLog, Book, RenderJob, SceneSpecRecord, User
from services.render_worker.worker import (
    cancel_render_job,
    enqueue_render_job,
    validate_scene_spec,
    validate_storyboard,
)


router = APIRouter(prefix="/factory", tags=["3d-factory"])


@router.get("/assets")
def list_assets(category: str | None = None, db: Session = Depends(get_db)):
    q = db.query(AssetLibraryItem)
    if category:
        q = q.filter(AssetLibraryItem.category == category)
    rows = q.order_by(AssetLibraryItem.category, AssetLibraryItem.code).all()
    return {
        "items": [
            {
                "id": a.id,
                "code": a.code,
                "name": a.name,
                "category": a.category,
                "description": a.description,
                "format": a.format,
                "version": a.version,
                "license": a.license,
                "dimensions": a.dimensions_json,
                "glb_path": a.glb_path,
                "thumbnail_path": a.thumbnail_path,
                "metadata": a.metadata_json,
            }
            for a in rows
        ]
    }


@router.get("/scenes")
def list_scene_specs(
    _ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "author", "editor", "reviewer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    rows = db.query(SceneSpecRecord).order_by(SceneSpecRecord.chapter_ref, SceneSpecRecord.scene_id).all()
    return {
        "items": [
            {
                "id": sc.id,
                "scene_id": sc.scene_id,
                "name": sc.name,
                "book_id": sc.book_id,
                "chapter_ref": sc.chapter_ref,
                "spec": sc.spec_json,
                "storyboard": sc.storyboard_json,
                "review_status": sc.review_status,
            }
            for sc in rows
        ]
    }


class SceneSpecCreateBody(BaseModel):
    spec: dict[str, Any]
    storyboard: dict[str, Any] | None = None
    book_id: str | None = None


@router.post("/scenes", status_code=201)
def upsert_scene_spec(
    body: SceneSpecCreateBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "author", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    if body.book_id:
        bk = db.query(Book).filter((Book.id == body.book_id) | (Book.slug == body.book_id)).first()
        require_book_editor(db, ctx, bk, allowed_roles=("lecturer", "producer", "author", "system_admin", "unit_admin"))
    try:
        validate_scene_spec(body.spec)
        if body.storyboard:
            validate_storyboard(body.storyboard)
    except jsonschema.ValidationError as exc:
        raise HTTPException(status_code=400, detail=f"SceneSpec/Storyboard không hợp lệ theo JSON Schema: {exc.message}") from exc

    sid = body.spec["scene_id"]
    rec = db.query(SceneSpecRecord).filter(SceneSpecRecord.scene_id == sid).first()
    if rec:
        rec.name = body.spec["name"]
        rec.spec_json = body.spec
        rec.storyboard_json = body.storyboard
        rec.chapter_ref = body.spec.get("chapter_ref")
    else:
        rec = SceneSpecRecord(
            scene_id=sid,
            name=body.spec["name"],
            book_id=body.book_id,
            chapter_ref=body.spec.get("chapter_ref"),
            spec_json=body.spec,
            storyboard_json=body.storyboard,
            review_status="pending_review",
        )
        db.add(rec)
    db.add(AuditLog(actor_user_id=user.id, action="upsert_scene_spec", entity_type="scene_spec", entity_id=sid))
    db.commit()
    return {"id": rec.id, "scene_id": rec.scene_id}


@router.get("/jobs")
def list_render_jobs(
    _ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "author", "editor", "reviewer", "system_admin", "unit_admin")),
    db: Session = Depends(get_db),
):
    rows = db.query(RenderJob, SceneSpecRecord).join(SceneSpecRecord, RenderJob.scene_spec_id == SceneSpecRecord.id).order_by(RenderJob.created_at.desc()).all()
    return {
        "items": [
            {
                "id": j.id,
                "scene_spec_id": j.scene_spec_id,
                "scene_id": sc.scene_id,
                "scene_name": sc.name,
                "profile_name": j.profile_name,
                "status": j.status,
                "progress_pct": j.progress_pct,
                "current_frame": j.current_frame,
                "total_frames": j.total_frames,
                "outputs": j.outputs_json,
                "error_message": j.error_message,
                "created_at": j.created_at.isoformat(),
                "updated_at": j.updated_at.isoformat(),
            }
            for j, sc in rows
        ]
    }


class CreateRenderJobBody(BaseModel):
    scene_id: str
    profile_name: str = "draft"  # draft | standard | high_quality | mobile


@router.post("/jobs", status_code=201)
def create_render_job(
    body: CreateRenderJobBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    if body.profile_name not in {"draft", "standard", "high_quality", "mobile"}:
        raise HTTPException(status_code=400, detail="Render profile không hợp lệ.")
    sc = db.query(SceneSpecRecord).filter((SceneSpecRecord.scene_id == body.scene_id) | (SceneSpecRecord.id == body.scene_id)).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Không tìm thấy SceneSpec.")
    try:
        validate_scene_spec(sc.spec_json)
    except jsonschema.ValidationError as exc:
        raise HTTPException(status_code=400, detail=f"SceneSpec không đạt kiểm tra schema: {exc.message}") from exc

    job = RenderJob(
        scene_spec_id=sc.id,
        profile_name=body.profile_name,
        status="queued",
        progress_pct=0,
        requested_by=user.id,
    )
    db.add(job)
    db.add(AuditLog(actor_user_id=user.id, action="create_render_job", entity_type="render_job", entity_id=job.id))
    db.commit()
    enqueue_render_job(job.id, resume=False)
    return {"id": job.id, "status": job.status}


@router.post("/jobs/{job_id}/cancel")
def cancel_job(
    job_id: str,
    _ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "system_admin")),
):
    cancel_render_job(job_id)
    return {"id": job_id, "status": "cancelled"}


@router.post("/jobs/{job_id}/resume")
def resume_job(
    job_id: str,
    _ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "producer", "system_admin")),
    db: Session = Depends(get_db),
):
    job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Không tìm thấy render job.")
    enqueue_render_job(job.id, resume=True)
    return {"id": job.id, "status": "resuming"}


@router.get("/jobs/{job_id}/log")
def get_job_log(job_id: str, db: Session = Depends(get_db)):
    job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
    if not job or not job.log_path:
        return {"log": "Chưa có nhật ký render."}
    p = (ROOT_DIR / job.log_path).resolve()
    if not p.exists():
        return {"log": "Tệp nhật ký chưa được tạo."}
    return {"log": p.read_text(encoding="utf-8", errors="replace")[-12000:]}
