"""Hotspot Engine & Shared Cross-Textbook Resource Library endpoints."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import ensure_book_access, get_current_user_optional, is_privileged_editor, require_roles
from ..database import get_db
from ..models import AuditLog, Book, BookVersion, Hotspot, Page, Resource, ResourceLink, User


router = APIRouter(tags=["hotspots-resources"])


class HotspotCreate(BaseModel):
    book_id: str
    book_version_id: str
    pdf_page_index: int = Field(..., ge=1)
    anchor_text: str = Field(..., min_length=1)
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    w: float = Field(..., gt=0.0, le=1.0)
    h: float = Field(..., gt=0.0, le=1.0)
    polygon: list[list[float]] | None = None
    hotspot_type: str
    resource_ids: list[str] = Field(default_factory=list)
    explanation: str | None = None
    source_ref: str | None = None


class HotspotUpdate(BaseModel):
    x: float | None = Field(default=None, ge=0.0, le=1.0)
    y: float | None = Field(default=None, ge=0.0, le=1.0)
    w: float | None = Field(default=None, gt=0.0, le=1.0)
    h: float | None = Field(default=None, gt=0.0, le=1.0)
    polygon: list[list[float]] | None = None
    anchor_text: str | None = None
    hotspot_type: str | None = None
    resource_ids: list[str] | None = None
    explanation: str | None = None
    source_ref: str | None = None
    status: str | None = None


@router.get("/hotspots")
def list_hotspots(
    book_version_id: str,
    pdf_page_index: int | None = None,
    include_drafts: bool = False,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    ver = db.query(BookVersion).filter(BookVersion.id == book_version_id).first()
    if ver:
        bk = db.query(Book).filter(Book.id == ver.book_id).first()
        if bk:
            ensure_book_access(bk.access_scope, ctx, db=db, book_obj=bk)
    _, roles = ctx
    editor = is_privileged_editor(roles)
    q = db.query(Hotspot).filter(Hotspot.book_version_id == book_version_id)
    if not (include_drafts and editor):
        q = q.filter(Hotspot.status.in_(["approved", "published"]))
    if pdf_page_index is not None:
        q = q.filter(Hotspot.pdf_page_index == pdf_page_index)
    rows = q.order_by(Hotspot.pdf_page_index).all()
    all_rids = [rid for h in rows for rid in (h.resource_ids_json or [])]
    res_map = (
        {r.id: r.body_json or {} for r in db.query(Resource).filter(Resource.id.in_(list(set(all_rids)))).all()}
        if all_rids
        else {}
    )

    def _extract_3d(rids: list[str]) -> dict[str, Any]:
        for rid in rids:
            b = res_map.get(rid) or {}
            if b.get("glb_url") or b.get("simulation_slug") or b.get("asset_code"):
                return {
                    "simulation_slug": b.get("simulation_slug"),
                    "asset_code": b.get("asset_code"),
                    "glb_url": b.get("glb_url"),
                    "scene_glb_url": b.get("scene_glb_url"),
                    "asset_glb_url": b.get("asset_glb_url"),
                    "images": b.get("images") or [],
                }
        return {}

    return {
        "items": [
            {
                "id": h.id,
                "book_id": h.book_id,
                "book_version_id": h.book_version_id,
                "pdf_page_index": h.pdf_page_index,
                "printed_page_number": h.printed_page_number,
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
                "media_3d": _extract_3d(h.resource_ids_json or []),
            }
            for h in rows
        ]
    }


@router.post("/hotspots", status_code=201)
def create_hotspot(
    body: HotspotCreate,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    page = db.query(Page).filter(Page.book_version_id == body.book_version_id, Page.pdf_page_index == body.pdf_page_index).first()
    if not page:
        raise HTTPException(status_code=404, detail="Không tìm thấy trang PDF đích.")
    hs = Hotspot(
        book_id=body.book_id,
        book_version_id=body.book_version_id,
        page_id=page.id,
        pdf_page_index=body.pdf_page_index,
        printed_page_number=page.printed_page_number,
        anchor_text=body.anchor_text,
        x=body.x,
        y=body.y,
        w=body.w,
        h=body.h,
        polygon_json=body.polygon,
        hotspot_type=body.hotspot_type,
        resource_ids_json=body.resource_ids,
        explanation=body.explanation,
        source_ref=body.source_ref,
        status="draft",
        created_by=user.id,
    )
    db.add(hs)
    db.add(AuditLog(actor_user_id=user.id, action="create_hotspot", entity_type="hotspot", entity_id=hs.id))
    db.commit()
    return {"id": hs.id, "status": hs.status, "pdf_page_index": hs.pdf_page_index}


@router.patch("/hotspots/{hotspot_id}")
def update_hotspot(
    hotspot_id: str,
    body: HotspotUpdate,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "reviewer", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    hs = db.query(Hotspot).filter(Hotspot.id == hotspot_id).first()
    if not hs:
        raise HTTPException(status_code=404, detail="Không tìm thấy hotspot.")
    data = body.model_dump(exclude_none=True)
    if "resource_ids" in data:
        hs.resource_ids_json = data.pop("resource_ids")
    if "polygon" in data:
        hs.polygon_json = data.pop("polygon")
    for k, v in data.items():
        setattr(hs, k, v)
    db.add(AuditLog(actor_user_id=user.id, action="update_hotspot", entity_type="hotspot", entity_id=hs.id))
    db.commit()
    return {"id": hs.id, "x": hs.x, "y": hs.y, "w": hs.w, "h": hs.h, "status": hs.status}


@router.delete("/hotspots/{hotspot_id}")
def delete_hotspot(
    hotspot_id: str,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    hs = db.query(Hotspot).filter(Hotspot.id == hotspot_id).first()
    if not hs:
        raise HTTPException(status_code=404, detail="Không tìm thấy hotspot.")
    db.delete(hs)
    db.add(AuditLog(actor_user_id=user.id, action="delete_hotspot", entity_type="hotspot", entity_id=hotspot_id))
    db.commit()
    return {"deleted": True, "id": hotspot_id}


@router.get("/hotspots/check-integrity")
def check_hotspot_integrity(book_version_id: str, db: Session = Depends(get_db)):
    hotspots = db.query(Hotspot).filter(Hotspot.book_version_id == book_version_id).all()
    existing_res = {r.id for r in db.query(Resource.id).all()}
    issues = []
    for h in hotspots:
        if h.x + h.w > 1.01 or h.y + h.h > 1.01:
            issues.append({"hotspot_id": h.id, "issue": "out_of_bounds", "page": h.pdf_page_index})
        for rid in (h.resource_ids_json or []):
            if rid not in existing_res:
                issues.append({"hotspot_id": h.id, "issue": f"missing_resource:{rid}", "page": h.pdf_page_index})
    return {"total_checked": len(hotspots), "issues": issues}


@router.get("/resources")
def list_resources(
    category: str | None = None,
    domain: str | None = None,
    resource_type: str | None = None,
    q: str | None = None,
    include_unpublished: bool = False,
    ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    _, roles = ctx
    editor = is_privileged_editor(roles)
    rq = db.query(Resource)
    if not (include_unpublished and editor):
        rq = rq.filter(Resource.status.in_(["approved", "published"]))
    if category:
        rq = rq.filter(Resource.category == category)
    if domain:
        rq = rq.filter(Resource.domain == domain)
    if resource_type:
        rq = rq.filter(Resource.resource_type == resource_type)
    items = rq.order_by(Resource.created_at.desc()).all()
    out = []
    for r in items:
        if q and q.lower() not in f"{r.title} {r.description or ''} {r.source_citation or ''}".lower():
            continue
        links = db.query(ResourceLink).filter(ResourceLink.resource_id == r.id).all()
        out.append({
            "id": r.id,
            "slug": r.slug,
            "title": r.title,
            "resource_type": r.resource_type,
            "domain": r.domain,
            "category": r.category,
            "description": r.description,
            "body": r.body_json,
            "media_url": r.media_url,
            "source_citation": r.source_citation,
            "is_ai_generated": r.is_ai_generated,
            "ai_label": r.ai_label,
            "license_info": r.license_info,
            "status": r.status,
            "linked_books_count": len({lk.book_version_id for lk in links}),
        })
    return {"items": out, "total": len(out)}


class ResourceCreate(BaseModel):
    slug: str
    title: str
    resource_type: str
    domain: str = "generic_textbook"
    category: str = "general"
    description: str | None = None
    body: dict[str, Any] = Field(default_factory=dict)
    media_url: str | None = None
    source_citation: str | None = None
    is_ai_generated: bool = False
    ai_label: str | None = None
    license_info: str = "Trường Đại học Thủy lợi - Học liệu nội bộ"


@router.post("/resources", status_code=201)
def create_resource(
    body: ResourceCreate,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "producer", "system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    if db.query(Resource).filter(Resource.slug == body.slug).first():
        raise HTTPException(status_code=400, detail="Slug học liệu đã tồn tại.")
    r = Resource(
        slug=body.slug,
        title=body.title,
        resource_type=body.resource_type,
        domain=body.domain,
        category=body.category,
        description=body.description,
        body_json=body.body,
        media_url=body.media_url,
        source_citation=body.source_citation,
        is_ai_generated=body.is_ai_generated,
        ai_label=body.ai_label,
        license_info=body.license_info,
        status="draft",
        created_by=user.id,
    )
    db.add(r)
    db.commit()
    return {"id": r.id, "slug": r.slug, "status": r.status}


class LinkResourceBody(BaseModel):
    book_version_id: str
    chapter_id: str | None = None
    pdf_page_index: int | None = None


@router.post("/resources/{resource_id}/link", status_code=201)
def link_resource_to_book(
    resource_id: str,
    body: LinkResourceBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("lecturer", "author", "editor", "system_admin")),
    db: Session = Depends(get_db),
):
    r = db.query(Resource).filter(Resource.id == resource_id).first()
    bv = db.query(BookVersion).filter(BookVersion.id == body.book_version_id).first()
    if not r or not bv:
        raise HTTPException(status_code=404, detail="Không tìm thấy học liệu hoặc phiên bản sách.")
    lk = ResourceLink(
        resource_id=r.id,
        book_version_id=bv.id,
        chapter_id=body.chapter_id,
        pdf_page_index=body.pdf_page_index,
    )
    db.add(lk)
    db.commit()
    return {"id": lk.id, "resource_id": r.id, "book_version_id": bv.id}
