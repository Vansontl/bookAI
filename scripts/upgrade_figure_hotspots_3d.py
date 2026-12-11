"""Expand all 96 textbook Figure Hotspot rects onto actual PDF image bounds and link 3D GLB/Simulation models."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pymupdf

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.database import SessionLocal
from services.api.app.models import AssetLibraryItem, Book, BookVersion, Figure, Hotspot, Resource, Simulation


def _map_figure_to_3d(caption: str, chapter_hint: int, pdf_page: int = 0) -> tuple[str, str, str | None]:
    """Deterministically map any textbook figure caption/code/page to (simulation_slug, asset_code, figure_model_code)."""
    t = caption.lower()
    fc_match = re.search(r"hình\s+([0-9]+(?:\.[0-9]+)?(?:-[0-9]+)?)", t)
    fcode = fc_match.group(1) if fc_match else ""

    # 1. Exact Ch.1 Diagram & Foundation Figures
    if fcode == "1.1" or "cấu tạo của đất" in t:
        return "ch1-three-phase-soil-foundations", "geo_stratified_soil", "fig_three_phase_soil"
    if fcode == "1.2" or "thành phần hạt" in t or "cấp phối" in t:
        return "ch1-three-phase-soil-foundations", "geo_stratified_soil", "fig_grain_sieve_curve"
    if fcode in ("1.4", "1.5") or "móng băng" in t:
        return "ch1-shallow-foundations-stress", "st_foundations", "st_strip_foundation"
    if fcode in ("1.6", "1.7", "1.8") or "móng bè" in t or "bè có gân" in t:
        return "ch1-shallow-foundations-stress", "st_foundations", "st_raft_foundation"
    if "móng đơn" in t:
        return "ch1-shallow-foundations-stress", "st_foundations", None
    if fcode == "1.9" or ("móng cọc" in t and chapter_hint == 1):
        return "ch1-three-phase-soil-foundations", "st_bored_pile", None

    # 2. Exact Ch.2 Soft Ground Improvement & Compaction Figures (check Jet Grouting "3 pha" BEFORE generic rules!)
    if fcode == "2.1" or "dung trọng khô" in t or "proctor" in t:
        return "ch2-surface-compaction", "eq_vibratory_roller", "fig_proctor_compaction"
    if fcode == "2.2" or "đầm lăn" in t or "lu " in t:
        return "ch2-surface-compaction", "eq_vibratory_roller", None
    if fcode in ("2.4", "2.5") or "đầm nện sâu" in t:
        return "ch2-dynamic-compaction", "eq_dynamic_tamper", None
    if fcode in ("2.6", "2.7") or "đầm chấn động sâu" in t:
        return "ch2-vibro-compaction", "eq_vibroflot_probe", None
    if fcode == "2.8" or (fcode == "2.10" and pdf_page < 60) or "vải địa" in t or "thế nền" in t:
        return "ch2-soil-replacement-cushion", "geo_stratified_soil", "st_geotextile_sand_cushion"
    if fcode in ("2.34", "2.35", "2.36") or "đơn pha" in t or "2 pha" in t or ("3 pha" in t and chapter_hint == 2):
        return "ch2-jet-grouting", "eq_jet_grout_rig", "st_jet_grout_nozzle"
    if fcode == "2.37" or "phụt vữa cao áp" in t:
        return "ch2-jet-grouting", "eq_jet_grout_rig", None
    if fcode in ("2.30", "2.31", "2.32") or "khoan trộn sâu" in t or "xi măng đất" in t:
        return "ch2-dsm-deep-soil-mixing", "eq_dsm_mixer_rig", None
    if fcode in ("2.27", "2.29") or ("cọc tre" in t and "máy đào" not in t) or "cọc tràm" in t:
        return "ch2-bamboo-melaleuca-piles", "eq_excavator_pit", "st_bamboo_melaleuca_piles"
    if fcode == "2.28" or ("cọc tre" in t and "máy đào" in t):
        return "ch2-bamboo-melaleuca-piles", "eq_excavator_pit", None
    if fcode in ("2.21", "2.23", "2.24", "2.25", "2.26") or (fcode == "2.10" and pdf_page >= 60) or "cọc cát" in t or "ống vách đến cao trình" in t or "rút ống vách khéo" in t or "cát tiêu chuẩn" in t or "đóng ống vách" in t:
        return "ch2-sand-piles", "eq_crawler_crane", "st_sand_pile_cluster"
    if fcode in ("2.17", "2.18") or "chân không" in t or "nilon" in t or "màng kín" in t:
        return "ch2-vacuum-consolidation", "eq_vacuum_pump_membrane", None
    if fcode == "2.13" or "thiết bị thi công bấc thấm" in t or "cắm bấc" in t:
        return "ch2-pvd-sand-drainage", "eq_pvd_mandrel_rig", None
    if fcode == "2.14" or "trải vải" in t:
        return "ch2-pvd-sand-drainage", "st_pvd_drain", "st_geotextile_sand_cushion"
    if fcode == "2.15" or "đắp lớp gia tải" in t or "gia tải" in t:
        return "ch2-pvd-surcharge-embankment", "st_pvd_drain", None
    if fcode == "2.12" or "bấc thấm" in t:
        return "ch2-pvd-sand-drainage", "st_pvd_drain", None

    # 3. Ch.3 Seepage & Grout Curtain
    if fcode == "3.4" or "ống măng séc" in t or "tampon kép" in t:
        return "ch3-sleeve-pipe-sand-gravel", "st_sleeve_pipe", None
    if fcode == "3.8" or "đào hào" in t or ("bentonite" in t and chapter_hint == 3):
        return "ch3-bentonite-slurry-trench", "eq_trench_grab", None
    if fcode in ("3.1", "3.2", "3.3") or "tuần hoàn" in t or "đợt phụt" in t or "phụt vữa một chiều" in t:
        return "ch3-grouting-topdown-circulating", "eq_grout_pump_mixer", None

    # 4. Ch.4 Driven, Static Pressed, Bored & Steel Piles + QC Testing
    if fcode in ("4.1", "4.2-1", "4.2-2") or "nối cọc" in t or "cấu tạo cọc bê tông" in t:
        return "ch4-precast-lifting-splicing", "st_bored_pile", "st_precast_pile_splice"
    if fcode == "4.8" or "đóng cọc" in t:
        return "ch4-driven-precast-pile", "eq_pile_driver_rig", None
    if fcode in ("4.9", "4.10", "4.11", "4.12", "4.25", "4.27", "4.28", "4.29") or "siêu âm" in t or "nén tĩnh" in t or "chuyển vị" in t or "đúc mẫu" in t or "đánh giá chất lượng cọc" in t:
        return "ch4-bored-pile-qc-testing", "eq_pile_qc_kit", None
    if fcode in ("4.16", "4.17") or "giá ép" in t or "ép cọc" in t:
        return "ch4-static-pile-pressing", "eq_static_pile_press", None
    if fcode == "4.18" or "búa rung" in t:
        return "ch4-vibratory-pile-driving", "eq_vibro_hammer", None
    if fcode == "4.22" or "ống vách bằng thép" in t:
        return "ch4-bored-pile-construction", "st_steel_casing", None
    if fcode == "4.23" or "lồng cốt thép" in t:
        return "ch4-bored-pile-construction", "st_rebar_cage", None
    if fcode == "4.24" or "ống đổ" in t or "tremie" in t:
        return "ch4-bored-pile-construction", "st_tremie_pipe", None
    if fcode in ("4.30", "4.31", "4.32") or "cọc ống thép" in t or "búa diezel" in t:
        return "ch4-steel-pile-construction", "eq_pile_driver_rig", None
    if fcode == "4.21" or "cọc khoan nhồi" in t:
        return "ch4-bored-pile-construction", "eq_bored_pile_rig", None

    # 5. Ch.5 Deep Excavation Support & Retaining Walls
    if fcode == "5.4" or "cừ thép" in t or "cừ thép" in t:
        return "ch5-larsen-sheet-pile-strut", "st_larsen_sheet_pile", None
    if fcode in ("5.5", "5.6", "5.7", "5.13", "5.14") or "cừ bê tông dự ứng lực" in t or "khung dẫn hướng" in t or "cọc giao nhau" in t or "khung chuẩn" in t:
        return "ch5-prestressed-concrete-sheet-pile", "st_pc_sheet_pile_jet", None
    if fcode == "5.10" or "top down" in t:
        return "ch5-excavation-topdown-hazards", "st_strut_bracing", None
    if fcode == "5.11" or "mái hố móng" in t:
        return "ch5-open-cut-slope-dewatering", "eq_excavator_pit", None
    if fcode == "5.19" or "tấm tường" in t or "stop-end" in t or "barrette" in t:
        return "ch5-barrette-diaphragm-wall", "st_barrette_panel", None
    if fcode == "5.21" or "neo đất" in t:
        return "ch5-ground-anchors", "eq_anchor_drill_jack", None
    if fcode == "5.24" or "dầm hai đầu ngàm" in t or "dầm hai đầu ngàm" in t:
        return "ch5-larsen-sheet-pile-strut", "st_strut_bracing", None
    if fcode == "5.25" or "bê tông trong nước" in t or "bịt đáy" in t:
        return "ch5-bottom-sealing-plug", "st_seal_plug", None

    # 6. Ch.6 BIM, PLAXIS, IoT & Digital Twin
    if fcode in ("6.4", "6.9", "6.10", "6.11") or "plaxis" in t or "paxis" in t:
        return "ch6-plaxis-staged-analysis", "st_larsen_sheet_pile", "st_plaxis_fem_mesh"
    if fcode in ("6.14", "6.15", "6.16", "6.17", "6.18") or "iot" in t or "bản sao số" in t or "gis" in t or "primavera" in t or "project" in t or "aconex" in t:
        return "ch6-iot-dms-gis-monitoring", "eq_iot_sensors", None
    if fcode in ("6.1", "6.2", "6.3", "6.5", "6.6", "6.7", "6.8", "6.12") or "bim" in t or "navisworks" in t or "revit" in t or "tekla" in t or "autocad" in t or "sap2000" in t:
        return "ch6-bim4d-iot-digital-twin", "geo_urban_site", None

    fallback_by_ch = {
        1: ("ch1-three-phase-soil-foundations", "st_foundations", None),
        2: ("ch2-pvd-preloading-vacuum", "eq_pvd_mandrel_rig", None),
        3: ("ch3-rock-grouting-curtain", "st_sleeve_pipe", None),
        4: ("ch4-bored-pile-construction", "eq_bored_pile_rig", None),
        5: ("ch5-deep-excavation-urban", "eq_anchor_drill_jack", None),
        6: ("ch6-bim4d-iot-digital-twin", "eq_iot_sensors", None),
    }
    return fallback_by_ch.get(chapter_hint, ("ch4-bored-pile-construction", "eq_bored_pile_rig", None))


def _expand_bbox_over_image(page: pymupdf.Page, cap_x: float, cap_y: float, cap_w: float, cap_h: float) -> tuple[float, float, float, float]:
    """Expand caption strip bbox upward to enclose the actual diagram/image on the PDF page."""
    pw, ph = page.rect.width, page.rect.height
    if pw <= 0 or ph <= 0:
        return cap_x, cap_y, cap_w, cap_h

    cap_bottom = min(0.99, cap_y + cap_h)
    best_boxes: list[tuple[float, float, float, float]] = []

    for info in page.get_image_info(xrefs=False):
        bx0, by0, bx1, by1 = info["bbox"]
        nx0, ny0, nx1, ny1 = bx0 / pw, by0 / ph, bx1 / pw, by1 / ph
        # Image sits directly above caption (within ~35% page height gap below image bottom -> caption top)
        if (nx1 - nx0) > 0.04 and (ny1 - ny0) > 0.025 and ny1 <= cap_bottom + 0.02 and (cap_y - ny1) < 0.14 and ny0 >= 0.03:
            best_boxes.append((max(0.05, nx0), max(0.03, ny0), min(0.95, nx1), ny1))

    if not best_boxes:
        for drw in page.get_drawings():
            r = drw.get("rect")
            if not r:
                continue
            nx0, ny0, nx1, ny1 = r.x0 / pw, r.y0 / ph, r.x1 / pw, r.y1 / ph
            if (nx1 - nx0) > 0.12 and (ny1 - ny0) > 0.04 and ny1 <= cap_bottom + 0.02 and (cap_y - ny1) < 0.14:
                best_boxes.append((max(0.05, nx0), max(0.03, ny0), min(0.95, nx1), ny1))

    if best_boxes:
        ux0 = min([cap_x] + [b[0] for b in best_boxes])
        uy0 = min([cap_y] + [b[1] for b in best_boxes])
        ux1 = max([cap_x + cap_w] + [b[2] for b in best_boxes])
        uy1 = cap_bottom
        w = max(0.14, min(0.94 - ux0, ux1 - ux0))
        h = max(0.08, min(0.98 - uy0, uy1 - uy0))
        # Clamp height sensibly if multiple diagrams exist on same page
        if h > 0.45:
            h = 0.24
            uy0 = max(0.04, cap_bottom - h)
        return round(ux0, 4), round(uy0, 4), round(w, 4), round(h, 4)

    # Fallback generous box directly above caption so clicking above the caption also hits
    ny0 = max(0.04, cap_y - 0.16)
    nx0 = max(0.08, min(cap_x, 0.22))
    nx1 = min(0.92, max(cap_x + cap_w, 0.78))
    return round(nx0, 4), round(ny0, 4), round(nx1 - nx0, 4), round(min(0.98 - ny0, cap_bottom - ny0), 4)


def main() -> None:
    db = SessionLocal()
    try:
        book = db.query(Book).filter(Book.slug == "cong-nghe-xu-ly-nen-mong").first()
        ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
        doc = pymupdf.open(ver.approved_pdf_path)

        sims = {s.slug: s for s in db.query(Simulation).all()}
        assets = {a.code: a for a in db.query(AssetLibraryItem).all()}
        res_by_id = {r.id: r for r in db.query(Resource).all()}
        figs_by_page_code = {(f.pdf_page_index, f.figure_code): f for f in db.query(Figure).all()}

        fig_hs = db.query(Hotspot).filter(Hotspot.book_version_id == ver.id, Hotspot.hotspot_type == "figure").all()
        expanded = 0
        linked = 0
        for h in fig_hs:
            m = re.search(r"Hình\s+(\d+)\.", h.anchor_text or "")
            ch_hint = int(m.group(1)) if m else 1
            if 1 <= (h.pdf_page_index or 0) <= len(doc):
                nx, ny, nw, nh = _expand_bbox_over_image(doc[h.pdf_page_index - 1], h.x, h.y, h.w, h.h)
                h.x, h.y, h.w, h.h = nx, ny, nw, nh
                expanded += 1

            sim_slug, asset_code, fig_model = _map_figure_to_3d(h.anchor_text or "", ch_hint, h.pdf_page_index or 0)
            sim = sims.get(sim_slug)
            asset = assets.get(asset_code)
            fig_glb = f"/storage/figure_models/{fig_model}/model.glb" if fig_model and (ROOT_DIR / "storage" / "figure_models" / fig_model / "model.glb").exists() else None
            preferred_glb = fig_glb or (asset.glb_path if asset and asset.glb_path else None) or (sim.glb_url if sim else None)
            sim_glb = sim.glb_url if sim else None

            # Also update Figure bbox_json if matched
            fc_m = re.match(r"(Hình\s+[0-9.\-]+)", h.anchor_text or "")
            if fc_m:
                fig_row = figs_by_page_code.get((h.pdf_page_index, fc_m.group(1).strip()))
                if fig_row:
                    fig_row.bbox_json = [h.x, h.y, h.w, h.h]

            # Update linked Figure Resource body_json with exact 3D mapping & GLB links
            for rid in (h.resource_ids_json or []):
                r = res_by_id.get(rid)
                if r:
                    body = dict(r.body_json or {})
                    body["simulation_slug"] = sim_slug
                    body["asset_code"] = fig_model or asset_code
                    body["glb_url"] = preferred_glb
                    body["scene_glb_url"] = sim_glb
                    body["asset_glb_url"] = fig_glb or (asset.glb_path if asset else None)
                    r.body_json = body
                    linked += 1

        db.commit()
        print(f"Upgraded figure hotspots: total={len(fig_hs)}, expanded_bboxes={expanded}, linked_resources={linked}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
