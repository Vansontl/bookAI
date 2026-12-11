"""System configuration (configurable branding/AI), health, and environment doctor."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..auth import require_roles
from ..config import ROOT_DIR
from ..database import get_db
from ..models import AuditLog, SystemSetting, User


router = APIRouter(prefix="/system", tags=["system"])


DEFAULT_BRANDING = {
    "platform_name": "TLU SMARTBOOK STUDIO",
    "platform_subtitle": "Intelligent Interactive Textbook and Virtual Learning Platform",
    "slogan": "Đọc để hiểu – Quan sát để nhớ – Thực hành để vận dụng.",
    "institution": "Trường Đại học Thủy lợi",
    "development_team": "PentaMind",
    "advisors": "TS. Nguyễn Văn Sơn, PGS.TS. Đồng Kim Hạnh",
    "logo_url": "/storage/images/tlu_logo.png",
    "primary_color": "#0B4F8A",
    "secondary_color": "#1E3A5F",
    "accent_color": "#0EA5E9",
    "ai_mode": "offline_curated",
    "ai_base_url": "",
    "ai_model": "",
}


def get_branding_dict(db: Session) -> dict[str, Any]:
    row = db.query(SystemSetting).filter(SystemSetting.key == "branding_config").first()
    if not row or not isinstance(row.value_json, dict):
        return dict(DEFAULT_BRANDING)
    merged = dict(DEFAULT_BRANDING)
    merged.update(row.value_json)
    # Never expose ai_api_key to public config!
    merged.pop("ai_api_key", None)
    return merged


@router.get("/config")
def get_public_config(db: Session = Depends(get_db)):
    return get_branding_dict(db)


class UpdateConfigBody(BaseModel):
    platform_name: str | None = None
    platform_subtitle: str | None = None
    slogan: str | None = None
    institution: str | None = None
    development_team: str | None = None
    advisors: str | None = None
    logo_url: str | None = None
    primary_color: str | None = None
    secondary_color: str | None = None
    accent_color: str | None = None
    ai_mode: str | None = None
    ai_base_url: str | None = None
    ai_model: str | None = None
    ai_api_key: str | None = None


@router.put("/config")
def update_config(
    body: UpdateConfigBody,
    ctx: tuple[User, list[str]] = Depends(require_roles("system_admin")),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    row = db.query(SystemSetting).filter(SystemSetting.key == "branding_config").first()
    cur = dict(DEFAULT_BRANDING)
    if row and isinstance(row.value_json, dict):
        cur.update(row.value_json)
    updates = body.model_dump(exclude_none=True)
    if "ai_mode" in updates and updates["ai_mode"] not in {"offline_curated", "ollama", "openai_compatible", "gemini_official"}:
        raise HTTPException(status_code=400, detail="Chế độ AI không hợp lệ.")
    cur.update(updates)
    if row:
        row.value_json = cur
        row.updated_by = user.id
    else:
        db.add(SystemSetting(key="branding_config", value_json=cur, updated_by=user.id))
    db.add(AuditLog(actor_user_id=user.id, action="update_system_config", entity_type="system_settings", entity_id="branding_config"))
    db.commit()
    return get_branding_dict(db)


@router.get("/doctor")
def system_doctor(_ctx: tuple[User, list[str]] = Depends(require_roles("system_admin", "lecturer", "producer"))):
    import sys
    sys.path.insert(0, str(ROOT_DIR))
    from scripts.doctor import run_doctor
    return run_doctor()
