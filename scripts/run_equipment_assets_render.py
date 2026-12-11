"""Launch Blender 4.5+ LTS to render all 36 Equipment & Component Studio 3D Assets and update SQLite."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.database import SessionLocal
from services.api.app.models import AssetLibraryItem
from services.render_worker.worker import find_blender_exe


def main() -> None:
    blender_exe = find_blender_exe()
    if not blender_exe:
        raise RuntimeError("BLENDER_EXECUTABLE not found! Run scripts/doctor.py first.")

    script_path = ROOT_DIR / "blender" / "pipeline" / "render_equipment_assets.py"
    cmd = [blender_exe, "--background", "--python-exit-code", "1", "--python", str(script_path)]
    if len(sys.argv) > 1:
        cmd.extend(["--", *sys.argv[1:]])

    print(f"Running Blender turntable asset renderer: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(ROOT_DIR), check=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Blender failed with exit code {proc.returncode}")

    db = SessionLocal()
    try:
        updated = 0
        for item in db.query(AssetLibraryItem).all():
            asset_dir = ROOT_DIR / "storage" / "assets" / item.code
            webp = asset_dir / "preview.webp"
            png = asset_dir / "preview.png"
            glb = asset_dir / "model.glb"
            if webp.exists():
                item.thumbnail_path = f"/storage/assets/{item.code}/preview.webp"
            elif png.exists():
                item.thumbnail_path = f"/storage/assets/{item.code}/preview.png"
            if glb.exists():
                item.glb_path = f"/storage/assets/{item.code}/model.glb"
            updated += 1
        db.commit()
        print(f"Updated {updated} AssetLibraryItem rows in SQLite with real 3D thumbnails & GLBs.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
