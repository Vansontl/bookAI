"""Run real Blender 4.5.17 LTS batch builds for flagship textbook scenes, update DB & write ASSET_INVENTORY.json."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from blender.scene_templates.foundation_scenes import build_foundation_scenes
from services.api.app.database import SessionLocal
from services.api.app.models import Book, RenderJob, SceneSpecRecord, Simulation
from services.render_worker.worker import run_render_job_thread


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Run Blender 4.5+ LTS batch builds for SmartBook 3D scenes.")
    parser.add_argument("--scenes", default="", help="Comma-separated scene_ids filter (optional).")
    parser.add_argument("--profile", default="draft", help="Render profile: draft|mobile|standard")
    args = parser.parse_args()
    filter_ids = {s.strip() for s in args.scenes.split(",") if s.strip()}

    scenes = build_foundation_scenes()
    tpl_dir = ROOT_DIR / "blender" / "scene_templates"
    sb_dir = ROOT_DIR / "blender" / "storyboard"
    tpl_dir.mkdir(parents=True, exist_ok=True)
    sb_dir.mkdir(parents=True, exist_ok=True)

    db = SessionLocal()
    inventory: list[dict] = []
    foundation_book = (
        db.query(Book)
        .filter(Book.slug.in_(["cong-nghe-xu-ly-nen-mong", "foundation-engineering"]))
        .first()
    )
    real_book_id = foundation_book.id if foundation_book else None

    try:
        for item in scenes:
            spec = item["spec"]
            if filter_ids and spec["scene_id"] not in filter_ids:
                continue
            if real_book_id:
                spec["book_id"] = real_book_id
            sb = item.get("storyboard")
            sim_slug = item["simulation_slug"]
            sid = spec["scene_id"]

            (tpl_dir / f"{sid}.scene_spec.json").write_text(
                json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            if sb:
                (sb_dir / f"{sid}.storyboard.json").write_text(
                    json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8"
                )

            rec = db.query(SceneSpecRecord).filter(SceneSpecRecord.scene_id == sid).first()
            if rec:
                rec.name = spec["name"]
                rec.book_id = real_book_id
                rec.spec_json = spec
                rec.storyboard_json = sb
                rec.review_status = spec["review_status"]
            else:
                rec = SceneSpecRecord(
                    scene_id=sid,
                    name=spec["name"],
                    book_id=real_book_id,
                    chapter_ref=spec["chapter_ref"],
                    spec_json=spec,
                    storyboard_json=sb,
                    review_status=spec["review_status"],
                )
                db.add(rec)
            db.flush()

            job = RenderJob(
                scene_spec_id=rec.id,
                profile_name=args.profile,
                status="queued",
                progress_pct=0,
            )
            db.add(job)
            db.commit()
            job_id = job.id
            print(f"\n>>> Starting real Blender render job {job_id} for {sid} ...")
            run_render_job_thread(job_id, resume=False)

            db.expire_all()
            done_job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
            print(f"<<< Finished {sid}: status={done_job.status}, outputs={done_job.outputs_json}")
            if done_job.status != "completed":
                print(f"ERROR rendering {sid}: {done_job.error_message}")
                continue

            outputs = done_job.outputs_json or {}
            sim = db.query(Simulation).filter(Simulation.slug == sim_slug).first()
            if sim:
                sim.glb_url = outputs.get("glb_url")
                sim.video_url = outputs.get("video_url")
                sim.captions_vtt_url = outputs.get("captions_vtt_url")
                sim.thumbnail_url = outputs.get("thumbnail_url")
                db.commit()
                print(f"Updated Simulation '{sim_slug}' -> glb={sim.glb_url}, video={sim.video_url}")

            # Record real file stats
            model_dir = ROOT_DIR / "storage" / "models" / sid
            files_info = {}
            for fn in ("scene.blend", "model.glb", "animation.mp4", "preview.webp", "thumbnail.webp", "captions.vtt", "captions.srt", "narration.txt"):
                fp = model_dir / fn
                if fp.exists():
                    files_info[fn] = {"bytes": fp.stat().st_size, "sha256": _sha256(fp)}
            inventory.append({
                "scene_id": sid,
                "simulation_slug": sim_slug,
                "job_id": job_id,
                "outputs": outputs,
                "files": files_info,
            })

        inv_path = ROOT_DIR / "ASSET_INVENTORY.json"
        merged_by_id: dict[str, dict] = {}
        if inv_path.exists() and filter_ids:
            try:
                old_data = json.loads(inv_path.read_text(encoding="utf-8"))
                for entry in old_data.get("generated_scenes", []):
                    if entry.get("scene_id"):
                        merged_by_id[entry["scene_id"]] = entry
            except Exception:
                merged_by_id = {}
        for entry in inventory:
            merged_by_id[entry["scene_id"]] = entry
        final_inventory = list(merged_by_id.values()) if (filter_ids and merged_by_id) else inventory
        inv_path.write_text(json.dumps({"generated_scenes": final_inventory}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nWrote {inv_path} ({len(final_inventory)} completed Blender scenes).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
