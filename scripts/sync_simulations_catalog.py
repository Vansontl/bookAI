"""Safely synchronize all 31 construction technique simulations & asset catalog rows into tlu_smartbook.db."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from scripts.seed_content_data import ASSET_LIBRARY_CATALOG, ASSET_METADATA_BY_CODE, SIMULATIONS_CATALOG
from services.api.app.database import SessionLocal, init_db
from services.api.app.models import AssetLibraryItem, Book, BookVersion, Chapter, Resource, ResourceLink, Simulation, User


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        book = db.query(Book).filter(Book.slug == "cong-nghe-xu-ly-nen-mong").first()
        if not book:
            raise RuntimeError("Foundation textbook not found in DB!")
        ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
        lecturer = db.query(User).filter(User.email == "lecturer@tlu.edu.vn").first() or db.query(User).first()
        chapters = {c.chapter_number: c for c in db.query(Chapter).filter(Chapter.book_version_id == ver.id).all()}

        created_sims = 0
        updated_sims = 0
        for sim_d in SIMULATIONS_CATALOG:
            sim = db.query(Simulation).filter(Simulation.slug == sim_d["slug"]).first()
            if sim:
                sim.title = sim_d["title"]
                sim.chapter_number = sim_d["chapter_number"]
                sim.simulation_level = sim_d["simulation_level"]
                sim.level_badge = sim_d["level_badge"]
                sim.description = sim_d["description"]
                sim.steps_json = sim_d["steps"]
                sim.parameters_json = sim_d["parameters"]
                sim.simplification_note = sim_d["simplification_note"]
                sim.source_ref = sim_d["source_ref"]
                updated_sims += 1
            else:
                sim = Simulation(
                    slug=sim_d["slug"],
                    title=sim_d["title"],
                    book_id=book.id,
                    chapter_number=sim_d["chapter_number"],
                    simulation_level=sim_d["simulation_level"],
                    level_badge=sim_d["level_badge"],
                    domain="foundation_engineering",
                    description=sim_d["description"],
                    steps_json=sim_d["steps"],
                    parameters_json=sim_d["parameters"],
                    simplification_note=sim_d["simplification_note"],
                    source_ref=sim_d["source_ref"],
                    status="pending_review",
                )
                db.add(sim)
                db.flush()
                created_sims += 1

            res_slug = f"sim-res-{sim.slug}"
            res = db.query(Resource).filter(Resource.slug == res_slug).first()
            if not res:
                res = Resource(
                    slug=res_slug,
                    title=f"Mô phỏng 3D tương tác: {sim.title}",
                    resource_type="model_3d",
                    domain="foundation_engineering",
                    category="simulations",
                    description=sim.description,
                    body_json={
                        "simulation_slug": sim.slug,
                        "level_badge": sim.level_badge,
                        "steps": sim.steps_json,
                        "simplification_note": sim.simplification_note,
                    },
                    source_citation=sim.source_ref,
                    is_ai_generated=True,
                    ai_label="Học liệu mô phỏng 3D giáo dục – Chờ kiểm duyệt chuyên môn",
                    status="pending_review",
                    created_by=lecturer.id if lecturer else None,
                )
                db.add(res)
                db.flush()

                ch = chapters.get(sim.chapter_number)
                if ch and ver:
                    db.add(
                        ResourceLink(
                            resource_id=res.id,
                            book_version_id=ver.id,
                            chapter_id=ch.id,
                            pdf_page_index=ch.pdf_page_start,
                        )
                    )
            else:
                res.title = f"Mô phỏng 3D tương tác: {sim.title}"
                res.description = sim.description
                res.body_json = {
                    "simulation_slug": sim.slug,
                    "level_badge": sim.level_badge,
                    "steps": sim.steps_json,
                    "simplification_note": sim.simplification_note,
                }

        added_assets = 0
        updated_assets = 0
        for code, name, cat, desc, dims in ASSET_LIBRARY_CATALOG:
            rich_meta = ASSET_METADATA_BY_CODE.get(code, {})
            existing = db.query(AssetLibraryItem).filter(AssetLibraryItem.code == code).first()
            if not existing:
                db.add(
                    AssetLibraryItem(
                        code=code,
                        name=name,
                        category=cat,
                        description=desc,
                        format="bpy+glb",
                        license="CC-BY-4.0-TLU",
                        dimensions_json=dims,
                        metadata_json=rich_meta,
                    )
                )
                added_assets += 1
            else:
                existing.name = name
                existing.category = cat
                existing.description = desc
                existing.dimensions_json = dims
                existing.metadata_json = rich_meta
                updated_assets += 1

        db.commit()
        total = db.query(Simulation).count()
        total_assets = db.query(AssetLibraryItem).count()
        print(
            f"Synced simulations: total={total} (created={created_sims}, updated={updated_sims}), "
            f"assets={total_assets} (added={added_assets}, updated={updated_assets})"
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
