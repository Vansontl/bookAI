"""Schema-validated SceneSpecs for all 22 dedicated construction technique simulations in Chapters 2-6."""
from __future__ import annotations

from typing import Any

from scripts.seed_simulations_extended import EXTENDED_SIMULATIONS_CATALOG

SCENE_META_BY_SLUG: dict[str, dict[str, Any]] = {
    # Chapter 2
    "ch2-surface-compaction": {
        "scene_id": "ch2_dam_nen_be_mat",
        "section": "Mục 2.1.1 – 2.1.4.1 — Đầm nén bề mặt",
        "cam_loc": [9.5, -20.5, 4.8],
        "cam_tgt": [0.0, 1.0, -1.8],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 12.0},
    },
    "ch2-dynamic-compaction": {
        "scene_id": "ch2_dam_nen_sau",
        "section": "Mục 2.1.4.2 — Đầm nện sâu (Dynamic Compaction)",
        "cam_loc": [9.5, -23.5, 5.2],
        "cam_tgt": [0.0, 0.8, -0.8],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch2-vibro-compaction": {
        "scene_id": "ch2_dam_chan_dong_sau",
        "section": "Mục 2.1.4.3 — Đầm chấn động sâu (Vibro-Compaction)",
        "cam_loc": [9.5, -23.0, 5.0],
        "cam_tgt": [0.0, 0.8, -1.2],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch2-soil-replacement-cushion": {
        "scene_id": "ch2_the_nen_lop_dem",
        "section": "Mục 2.2 — Thế nền bằng lớp đệm cát/đá & vải địa",
        "cam_loc": [9.0, -21.0, 4.6],
        "cam_tgt": [0.0, 0.8, -2.0],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch2-vacuum-consolidation": {
        "scene_id": "ch2_co_ket_chan_khong",
        "section": "Mục 2.3.2 — Cố kết chân không (Vacuum Consolidation)",
        "cam_loc": [9.5, -22.5, 5.2],
        "cam_tgt": [-0.5, 0.8, -1.8],
        "lens": 19,
        "dims": {"width_m": 18.0, "depth_m": 14.0, "height_m": 12.0},
    },
    "ch2-sand-piles": {
        "scene_id": "ch2_coc_cat",
        "section": "Mục 2.4 — Thi công Cọc cát đầm chặt",
        "cam_loc": [9.5, -22.5, 4.8],
        "cam_tgt": [0.0, 0.8, -1.5],
        "lens": 19,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch2-bamboo-melaleuca-piles": {
        "scene_id": "ch2_coc_tre_tram",
        "section": "Mục 2.5 — Thi công Cọc tre, Cọc gỗ & Cọc tràm ngập nước",
        "cam_loc": [8.5, -19.5, 4.4],
        "cam_tgt": [0.0, 0.8, -2.2],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 12.0},
    },
    "ch2-dsm-deep-soil-mixing": {
        "scene_id": "ch2_khoan_tron_sau_cdm",
        "section": "Mục 2.6.2 — Cọc xi măng đất Khoan trộn sâu (CDM)",
        "cam_loc": [10.0, -26.0, 5.8],
        "cam_tgt": [-0.2, 0.8, 0.2],
        "lens": 18,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch2-jet-grouting": {
        "scene_id": "ch2_jet_grouting",
        "section": "Mục 2.6.3 — Cọc xi măng đất Phụt vữa áp lực cao (Jet Grouting)",
        "cam_loc": [9.5, -23.0, 5.2],
        "cam_tgt": [0.2, 0.8, -1.2],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    # Chapter 3
    "ch3-rock-grouting-curtain": {
        "scene_id": "ch3_khoan_phut_nen_da",
        "section": "Mục 3.2 — Khoan phụt vữa màn chống thấm nền đá nứt nẻ",
        "cam_loc": [11.2, -28.0, 6.4],
        "cam_tgt": [-0.2, 0.8, 0.4],
        "lens": 17,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch3-sleeve-pipe-sand-gravel": {
        "scene_id": "ch3_ong_mang_sec_cat_soi",
        "section": "Mục 3.3 — Khoan phụt nền cát sỏi (Ống măng séc & Tampon kép)",
        "cam_loc": [8.5, -20.5, 4.4],
        "cam_tgt": [0.2, 0.6, -2.5],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch3-bentonite-slurry-trench": {
        "scene_id": "ch3_tuong_hao_bentonite",
        "section": "Mục 3.4 — Chống thấm bằng Tường hào Bentonite",
        "cam_loc": [9.5, -23.5, 5.4],
        "cam_tgt": [0.0, 0.8, -1.0],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    # Chapter 4
    "ch4-driven-precast-pile": {
        "scene_id": "ch4_dong_coc_bua_diesel",
        "section": "Mục 4.1.3 — Hạ cọc BTCT đúc sẵn bằng Búa đóng cọc",
        "cam_loc": [8.5, -24.5, 5.2],
        "cam_tgt": [-0.3, 0.5, -0.4],
        "lens": 19,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch4-static-pile-pressing": {
        "scene_id": "ch4_ep_coc_tinh",
        "section": "Mục 4.1.4 — Hạ cọc BTCT / PHC bằng Máy ép cọc tĩnh",
        "cam_loc": [10.2, -26.0, 5.8],
        "cam_tgt": [0.0, 0.6, 0.0],
        "lens": 18,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch4-vibratory-pile-driving": {
        "scene_id": "ch4_rung_ha_coc",
        "section": "Mục 4.1.5 — Hạ cọc bằng Búa rung cao tần",
        "cam_loc": [8.5, -23.5, 5.2],
        "cam_tgt": [-0.3, 0.5, -0.8],
        "lens": 19,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch4-steel-pile-construction": {
        "scene_id": "ch4_thi_cong_coc_thep",
        "section": "Mục 4.3 — Thi công Cọc thép hình H & Cọc ống thép",
        "cam_loc": [9.0, -23.5, 5.2],
        "cam_tgt": [-0.2, 0.6, -1.0],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    # Chapter 5
    "ch5-larsen-sheet-pile-strut": {
        "scene_id": "ch5_cu_larsen_giang_chong",
        "section": "Mục 5.2–5.3 — Tường cừ thép Larsen & Hệ giằng chống ngang",
        "cam_loc": [12.5, -22.5, 8.8],
        "cam_tgt": [-1.0, 0.8, 0.0],
        "lens": 18,
        "dims": {"width_m": 20.0, "depth_m": 16.0, "height_m": 13.0},
    },
    "ch5-prestressed-concrete-sheet-pile": {
        "scene_id": "ch5_cu_bt_du_ung_luc",
        "section": "Mục 5.4 — Thi công Cừ ván BTDUL & Xói nước",
        "cam_loc": [9.5, -23.5, 5.4],
        "cam_tgt": [0.0, 0.6, -1.0],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch5-barrette-diaphragm-wall": {
        "scene_id": "ch5_tuong_barrette",
        "section": "Mục 5.5 — Thi công Tường trong đất (Tường Barrette)",
        "cam_loc": [9.5, -24.0, 5.4],
        "cam_tgt": [0.0, 0.8, -0.8],
        "lens": 19,
        "dims": {"width_m": 18.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch5-ground-anchors": {
        "scene_id": "ch5_neo_trong_dat",
        "section": "Mục 5.6 — Thi công Neo trong đất dự ứng lực",
        "cam_loc": [12.0, -22.0, 7.6],
        "cam_tgt": [-0.8, 0.6, -1.4],
        "lens": 19,
        "dims": {"width_m": 20.0, "depth_m": 16.0, "height_m": 13.0},
    },
    "ch5-bottom-sealing-plug": {
        "scene_id": "ch5_be_tong_bit_day",
        "section": "Mục 5.7 — Biện pháp Bảo vệ Đáy hố móng (Bê tông bịt đáy dưới nước)",
        "cam_loc": [10.5, -21.5, 6.2],
        "cam_tgt": [0.0, 0.8, -2.2],
        "lens": 20,
        "dims": {"width_m": 18.0, "depth_m": 14.0, "height_m": 13.0},
    },
    # Chapter 6
    "ch6-plaxis-staged-analysis": {
        "scene_id": "ch6_plaxis_staged_analysis",
        "section": "Mục 6.3 — Phân tích giai đoạn thi công & biến dạng (Minh họa PLAXIS FEM)",
        "cam_loc": [10.5, -21.0, 6.4],
        "cam_tgt": [0.0, 0.8, -2.0],
        "lens": 20,
        "dims": {"width_m": 18.0, "depth_m": 14.0, "height_m": 13.0},
    },
}


def build_extended_scenes(base_layers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build schema-validated SceneSpecs & 12-step animations for all 22 extended book techniques."""
    out: list[dict[str, Any]] = []
    for sim_d in EXTENDED_SIMULATIONS_CATALOG:
        slug = sim_d["slug"]
        meta = SCENE_META_BY_SLUG[slug]
        stages_raw = sim_d.get("steps", [])
        n_st = max(1, len(stages_raw))
        total_frames = 24
        step_frames = max(4, total_frames // n_st)

        stages = []
        for idx, st in enumerate(stages_raw):
            f_start = idx * step_frames + 1
            f_end = total_frames if idx == n_st - 1 else min(total_frames, (idx + 1) * step_frames)
            stages.append({
                "step_index": st["step_index"],
                "title": st["title"],
                "purpose": st["purpose"],
                "tasks": st.get("tasks", [st["title"]]),
                "equipment_used": st.get("equipment_used", ["Thiết bị thi công nền móng"]),
                "qc_checks": st.get("qc_checks", ["Kiểm tra nghiệm thu theo TCVN"]),
                "technical_notes": st.get("technical_notes", ""),
                "source_ref": st.get("source_ref", sim_d["source_ref"]),
                "frame_start": f_start,
                "frame_end": max(f_start, f_end),
            })

        spec = {
            "schema_version": "1.0.0",
            "scene_id": meta["scene_id"],
            "name": sim_d["title"],
            "description": sim_d["description"],
            "book_id": "cong-nghe-xu-ly-nen-mong",
            "chapter_ref": f"Chương {sim_d['chapter_number']}",
            "section_ref": meta["section"],
            "learning_objectives": [
                sim_d["steps"][0]["purpose"] if sim_d.get("steps") else sim_d["description"],
            ],
            "units": "meters",
            "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
            "dimensions": meta["dims"],
            "objects": [
                {
                    "id": meta["scene_id"],
                    "name": sim_d["title"],
                    "category": "structure",
                    "generator": meta["scene_id"],
                    "visible_from_stage": 1,
                }
            ],
            "materials": [
                {"id": "Mat_Default", "name": "Vật liệu địa kỹ thuật", "base_color": [0.42, 0.44, 0.46, 1.0], "roughness": 0.72}
            ],
            "equipment": [{"name": e} for e in (stages[0]["equipment_used"] if stages else ["Thiết bị thi công"])],
            "geology_layers": base_layers,
            "structural_elements": [{"name": sim_d["title"]}],
            "cameras": [
                {
                    "id": "cam_main",
                    "name": "Góc nhìn kỹ thuật chính",
                    "location": meta["cam_loc"],
                    "target": meta["cam_tgt"],
                    "lens_mm": meta["lens"],
                }
            ],
            "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
            "stages": stages,
            "animations": [{"target": meta["scene_id"], "type": "staged_construction"}],
            "labels": [{"id": "lbl_main", "text": sim_d["title"], "anchor_position": [0.0, 0.0, 1.2]}],
            "annotations": [],
            "principle_description": sim_d["description"],
            "input_parameters": {p["name"]: p["default"] for p in sim_d.get("parameters", [])},
            "simulation_level": sim_d["simulation_level"],
            "simplification_note": sim_d["simplification_note"],
            "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": sim_d["source_ref"]},
            "review_status": "pending_review",
            "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
        }
        out.append({"simulation_slug": slug, "spec": spec, "storyboard": None})
    return out
