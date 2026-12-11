"""Avatar Registry — tracks the authentic Google Flow TLU character and custom Flow uploads."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.config import settings
from services.api.app.models import Avatar, AvatarStateAsset, AvatarVersion

DEFAULT_AVATAR_CODE = "tlu_nu_sinh_v1"
REQUIRED_STATES = ("idle", "listening", "thinking", "greeting", "speaking", "speaking_neutral")


def avatar_root_dir(avatar_code: str = DEFAULT_AVATAR_CODE) -> Path:
    return settings.storage_path / "avatars" / avatar_code


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"exists": False}
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate,duration",
                "-of", "json",
                str(path),
            ],
            stderr=subprocess.DEVNULL,
            timeout=10,
            text=True,
        )
        data = json.loads(out)
        streams = data.get("streams") or []
        st = streams[0] if streams else {}
        return {
            "exists": True,
            "size_bytes": path.stat().st_size,
            "sha256": _sha256_file(path),
            "width": int(st.get("width") or 0),
            "height": int(st.get("height") or 0),
            "fps": st.get("r_frame_rate") or "25/1",
            "duration_sec": round(float(st.get("duration") or 0.0), 3),
        }
    except Exception:
        return {
            "exists": True,
            "size_bytes": path.stat().st_size,
            "sha256": _sha256_file(path),
        }


def inspect_avatar_folder(avatar_code: str = DEFAULT_AVATAR_CODE) -> dict[str, Any]:
    root = avatar_root_dir(avatar_code)
    states_dir = root / "states"
    states_info: dict[str, Any] = {}
    for st in REQUIRED_STATES:
        mp4 = states_dir / f"{st}.mp4"
        info = probe_video_file(mp4)
        if info.get("exists"):
            info["url"] = f"/storage/avatars/{avatar_code}/states/{st}.mp4"
        states_info[st] = info

    viseme_dir = root / "viseme_bank" / "speaking_neutral"
    viseme_manifest = viseme_dir / "manifest.json"
    portrait = root / "avatar_portrait.png"

    missing = [st for st, meta in states_info.items() if not meta.get("exists")]
    return {
        "avatar_code": avatar_code,
        "display_name": "Minh Anh — Nữ sinh viên TLU",
        "origin": "Google Flow (Reused Read-Only from TLU AI Kiosk V2.0)",
        "portrait_exists": portrait.is_file(),
        "portrait_url": f"/storage/avatars/{avatar_code}/avatar_portrait.png" if portrait.is_file() else None,
        "viseme_bank_ready": viseme_manifest.is_file() and (viseme_dir / "alpha_mask.png").is_file(),
        "viseme_manifest_url": f"/storage/avatars/{avatar_code}/viseme_bank/speaking_neutral/manifest.json" if viseme_manifest.is_file() else None,
        "states": states_info,
        "missing_states": missing,
        "is_ready": portrait.is_file() and bool(states_info.get("idle", {}).get("exists")),
    }


def ensure_default_avatar_seeded(db: Session) -> dict[str, Any]:
    """Ensure `tlu_nu_sinh_v1`, its AvatarVersion, and AvatarStateAssets exist in DB."""
    inv = inspect_avatar_folder(DEFAULT_AVATAR_CODE)
    avatar = db.query(Avatar).filter((Avatar.id == DEFAULT_AVATAR_CODE) | (Avatar.slug == DEFAULT_AVATAR_CODE)).first()
    portrait_sha = _sha256_file(avatar_root_dir(DEFAULT_AVATAR_CODE) / "avatar_portrait.png") if inv["portrait_exists"] else None

    if not avatar:
        avatar = Avatar(
            id=DEFAULT_AVATAR_CODE,
            slug=DEFAULT_AVATAR_CODE,
            name="Minh Anh — Trợ giảng AI TLU",
            role_title="Nữ sinh viên Trường Đại học Thủy lợi",
            origin_type="google_flow_reused",
            source_project="TLU_AI_KIOSK_V2_0",
            identity_hash=portrait_sha,
            preview_image_url=inv.get("portrait_url"),
            default_voice_id="piper-vi_VN-vais1000-medium-v1",
            is_default=True,
            status="active",
        )
        db.add(avatar)
        db.flush()

    ver_id = f"{DEFAULT_AVATAR_CODE}_ver1"
    ver = db.query(AvatarVersion).filter(AvatarVersion.id == ver_id).first()
    if not ver:
        ver = AvatarVersion(
            id=ver_id,
            avatar_id=avatar.id,
            version_tag="v1.0-flow",
            musetalk_avatar_id="tlu_avatar_v94_stream",
            resolution="1280x720",
            fps=25,
            notes="Tài nguyên Google Flow nguyên bản + Viseme Bank 7 khẩu hình + MuseTalk v1.5",
            is_active=True,
        )
        db.add(ver)
        db.flush()

    for st_name, meta in inv["states"].items():
        if not meta.get("exists"):
            continue
        exists = (
            db.query(AvatarStateAsset)
            .filter(AvatarStateAsset.avatar_version_id == ver.id, AvatarStateAsset.state_name == st_name)
            .first()
        )
        if not exists:
            db.add(
                AvatarStateAsset(
                    avatar_version_id=ver.id,
                    state_name=st_name,
                    video_url=meta["url"],
                    loop=True,
                    has_original_audio=False,
                    mute_original_audio=True,
                    duration_sec=float(meta.get("duration_sec") or 8.0),
                    sha256=meta.get("sha256"),
                    metadata_json={"width": meta.get("width", 1280), "height": meta.get("height", 720), "fps": meta.get("fps", "25/1")},
                )
            )
    db.commit()
    return inv


def write_inventory_json(avatar_code: str = DEFAULT_AVATAR_CODE) -> Path:
    inv = inspect_avatar_folder(avatar_code)
    out_path = avatar_root_dir(avatar_code) / "AVATAR_ASSET_INVENTORY.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path
