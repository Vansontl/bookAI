"""Schema-validated SceneSpecs for +14 Part 2 dedicated textbook process/QC/hazard scenes (total 45)."""
from __future__ import annotations

from typing import Any

from scripts.seed_simulations_part2 import PART2_SIMULATIONS_CATALOG

PART2_META_BY_SLUG: dict[str, dict[str, Any]] = {
    "ch1-shallow-foundations-stress": {
        "scene_id": "ch1_mong_nong_ung_suat",
        "section": "Mục 1.3.2 – 1.3.3 — Các loại Móng nông & Bầu ứng suất dưới đáy móng",
        "cam_loc": [9.5, -21.5, 4.8],
        "cam_tgt": [0.0, 0.8, -1.6],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch1-weak-vs-permeable-soil": {
        "scene_id": "ch1_nen_yeu_vs_nen_tham",
        "section": "Mục 1.2.2 — Phân biệt Nền đất yếu và Nền thấm",
        "cam_loc": [10.0, -23.0, 5.2],
        "cam_tgt": [0.0, 0.8, -1.2],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch2-pvd-sand-drainage": {
        "scene_id": "ch2_bac_tham_pvd_don_thuan",
        "section": "Mục 2.3.1.5 — Thi công Bấc thấm đứng đơn thuần & Đệm cát ngang",
        "cam_loc": [9.5, -23.5, 5.2],
        "cam_tgt": [0.0, 0.8, -0.8],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch2-pvd-surcharge-embankment": {
        "scene_id": "ch2_bac_tham_gia_tai_dat_dap",
        "section": "Mục 2.3.2.6 — Bấc thấm + Gia tải trước bằng đất đắp từng đợt",
        "cam_loc": [9.5, -22.5, 5.0],
        "cam_tgt": [0.0, 0.8, -1.2],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch2-soil-cement-qc": {
        "scene_id": "ch2_kiem_tra_coc_xi_mang_dat",
        "section": "Mục 2.6.4 — Kiểm tra chất lượng Cọc xi măng đất (Lõi UCS & Nén tĩnh)",
        "cam_loc": [9.5, -23.0, 5.0],
        "cam_tgt": [0.0, 0.8, -1.2],
        "lens": 19,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch3-grouting-topdown-circulating": {
        "scene_id": "ch3_phut_phan_doan_tuan_hoan",
        "section": "Mục 3.2.3 – 3.2.6 — Khoan phụt Từ trên xuống / Từ dưới lên & Tuần hoàn",
        "cam_loc": [10.5, -25.5, 5.8],
        "cam_tgt": [0.0, 0.8, -0.4],
        "lens": 18,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch3-grouting-incidents-table37": {
        "scene_id": "ch3_su_co_khoan_phut_bang37",
        "section": "Mục 3.3.9 & Bảng 3.7 — Xử lý sự cố Trào vữa, Mất áp, Thông lỗ",
        "cam_loc": [9.0, -21.5, 4.6],
        "cam_tgt": [0.0, 0.6, -2.0],
        "lens": 20,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch4-precast-lifting-splicing": {
        "scene_id": "ch4_cau_lap_han_noi_coc",
        "section": "Mục 4.1.2 — Chế tạo, Cẩu 2 điểm 0,21L & Hàn nối bản mã cọc",
        "cam_loc": [9.5, -24.5, 5.2],
        "cam_tgt": [0.0, 0.6, -0.2],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch4-bored-pile-dry-method": {
        "scene_id": "ch4_coc_nhoi_phuong_phap_kho",
        "section": "Mục 4.2.5 (Hình 4.19) — Cọc khoan nhồi Phương pháp Khô / Full Casing",
        "cam_loc": [9.5, -25.0, 5.4],
        "cam_tgt": [-0.3, 0.6, 0.0],
        "lens": 18,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch4-bored-pile-qc-testing": {
        "scene_id": "ch4_kiem_tra_sieu_am_osterberg",
        "section": "Mục 4.2.7.3 — Siêu âm CSL, PIT, PDA & Nén tĩnh / Osterberg",
        "cam_loc": [8.5, -20.5, 4.4],
        "cam_tgt": [0.0, 0.4, -2.6],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch4-bored-pile-defects": {
        "scene_id": "ch4_su_co_khuyet_tat_coc_nhoi",
        "section": "Mục 4.2.8 — Sự cố Sập vách, Trồi lồng thép, Thắt eo & Bùn đáy",
        "cam_loc": [8.5, -20.0, 4.2],
        "cam_tgt": [0.0, 0.4, -2.8],
        "lens": 21,
        "dims": {"width_m": 16.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch5-open-cut-slope-dewatering": {
        "scene_id": "ch5_dao_mai_doc_thoat_nuoc",
        "section": "Mục 5.1 – 5.2.1 — Đào hố móng mái dốc / bậc thang & hố bơm",
        "cam_loc": [10.0, -23.0, 5.6],
        "cam_tgt": [0.0, 1.0, -1.6],
        "lens": 20,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 13.0},
    },
    "ch5-excavation-topdown-hazards": {
        "scene_id": "ch5_top_down_va_su_co_ho_mong",
        "section": "Mục 5.2.3.3 & 5.3.5 — Chống đỡ Top-Down Kingpost & Sự cố hố móng",
        "cam_loc": [10.2, -25.5, 5.6],
        "cam_tgt": [0.0, 1.0, -0.4],
        "lens": 18,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
    },
    "ch6-iot-dms-gis-monitoring": {
        "scene_id": "ch6_giam_sat_iot_dms_gis",
        "section": "Mục 6.4 – 6.5 — Giám sát IoT (Inclinometer/Piezometer) liên kết DMS–GIS",
        "cam_loc": [10.2, -24.5, 5.8],
        "cam_tgt": [0.0, 1.0, -0.8],
        "lens": 19,
        "dims": {"width_m": 17.0, "depth_m": 14.0, "height_m": 13.0},
    },
}


def build_part2_scenes(base_layers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for sim_d in PART2_SIMULATIONS_CATALOG:
        slug = sim_d["slug"]
        meta = PART2_META_BY_SLUG[slug]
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
