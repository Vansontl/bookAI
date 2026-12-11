"""Avatar Preparation Manager — validates Flow frames, face/mouth crop bounds, and MuseTalk cache."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.config import settings
from services.api.app.models import AvatarPreparationCache
from .avatar_registry import DEFAULT_AVATAR_CODE, avatar_root_dir

DEFAULT_MUSETALK_ROOT = Path(r"C:\TLUAI_V7_RUNTIME\MuseTalk")
DEFAULT_MUSETALK_PY = Path(r"C:\TLUAI_V7_RUNTIME\.musetalk_venv\Scripts\python.exe")


def resolve_musetalk_paths() -> tuple[Path | None, Path | None, Path | None]:
    """Locate isolated MuseTalk Python venv + repo root + prepared avatar directory read-only."""
    py_candidates = [
        Path(settings.musetalk_python) if settings.musetalk_python else None,
        Path(os.environ.get("MUSETALK_PYTHON", "")) if os.environ.get("MUSETALK_PYTHON") else None,
        DEFAULT_MUSETALK_PY,
    ]
    py_exe = next((p for p in py_candidates if p and p.is_file()), None)

    root_candidates = [
        Path(settings.musetalk_root) if settings.musetalk_root else None,
        Path(os.environ.get("MUSETALK_ROOT", "")) if os.environ.get("MUSETALK_ROOT") else None,
        DEFAULT_MUSETALK_ROOT,
    ]
    muse_root = next((p for p in root_candidates if p and (p / "models" / "musetalkV15" / "unet.pth").is_file()), None)

    avatar_id = settings.musetalk_avatar_id or "tlu_avatar_v94_stream"
    prep_dir = None
    if muse_root:
        cand = muse_root / "results" / "v15" / "avatars" / avatar_id
        if (cand / "latents.pt").is_file() and (cand / "coords.pkl").is_file():
            prep_dir = cand
    return py_exe, muse_root, prep_dir


def verify_and_record_preparation(
    db: Session | None = None,
    avatar_code: str = DEFAULT_AVATAR_CODE,
) -> dict[str, Any]:
    """Check Viseme Bank bounding boxes + MuseTalk prepared tensors without corrupting existing assets."""
    root = avatar_root_dir(avatar_code)
    viseme_dir = root / "viseme_bank" / "speaking_neutral"
    viseme_manifest = viseme_dir / "manifest.json"
    viseme_ok = False
    viseme_frame_count = 0
    viseme_bbox_summary: dict[str, Any] = {}

    if viseme_manifest.is_file():
        data = json.loads(viseme_manifest.read_text(encoding="utf-8"))
        frames = data.get("frames") or []
        viseme_frame_count = len(frames)
        sprites_present = all((viseme_dir / f"viseme_{i}_{n}.png").is_file() for i, n in enumerate(["rest", "mbp", "fv", "ee", "ih", "aa", "oh"]))
        viseme_ok = sprites_present and (viseme_dir / "alpha_mask.png").is_file() and viseme_frame_count > 0
        if frames:
            cxs = [float(f["cx"]) for f in frames]
            cys = [float(f["cy"]) for f in frames]
            viseme_bbox_summary = {
                "tile_w": data.get("tile_w"),
                "tile_h": data.get("tile_h"),
                "fps": data.get("fps"),
                "cx_range": [round(min(cxs), 2), round(max(cxs), 2)],
                "cy_range": [round(min(cys), 2), round(max(cys), 2)],
            }

    py_exe, muse_root, prep_dir = resolve_musetalk_paths()
    muse_frames = 0
    if prep_dir and (prep_dir / "full_imgs").is_dir():
        muse_frames = len(list((prep_dir / "full_imgs").glob("*.png")))

    result = {
        "avatar_code": avatar_code,
        "viseme_bank_verified": viseme_ok,
        "viseme_frame_count": viseme_frame_count,
        "viseme_bbox": viseme_bbox_summary,
        "musetalk_python": str(py_exe) if py_exe else None,
        "musetalk_root": str(muse_root) if muse_root else None,
        "musetalk_prepared_dir": str(prep_dir) if prep_dir else None,
        "musetalk_prepared_frames": muse_frames,
        "musetalk_ready": bool(py_exe and muse_root and prep_dir),
    }

    if db is not None:
        ver_id = f"{avatar_code}_ver1"
        rec = (
            db.query(AvatarPreparationCache)
            .filter(AvatarPreparationCache.avatar_version_id == ver_id)
            .first()
        )
        if not rec:
            rec = AvatarPreparationCache(
                avatar_version_id=ver_id,
                runtime_avatar_id=settings.musetalk_avatar_id or "tlu_avatar_v94_stream",
                prepared=bool(result["musetalk_ready"] or viseme_ok),
                cache_dir=str(prep_dir or viseme_dir),
                landmarks_count=muse_frames or viseme_frame_count,
                viseme_bank_ready=viseme_ok,
                metadata_json=viseme_bbox_summary,
            )
            db.add(rec)
        else:
            rec.cache_dir = str(prep_dir or viseme_dir)
            rec.metadata_json = viseme_bbox_summary
            rec.landmarks_count = muse_frames or viseme_frame_count
            rec.viseme_bank_ready = viseme_ok
            rec.prepared = bool(result["musetalk_ready"] or viseme_ok)
        db.commit()

    return result
