"""Validated SceneSpecs & Storyboards for Giáo trình Công nghệ xử lý nền móng (All 9 Simulations across Ch.1-Ch.6)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema

ROOT_DIR = Path(__file__).resolve().parents[2]
SCENE_SCHEMA = json.loads((ROOT_DIR / "packages" / "schemas" / "scene_spec.schema.json").read_text(encoding="utf-8"))
STORYBOARD_SCHEMA = json.loads((ROOT_DIR / "packages" / "schemas" / "storyboard.schema.json").read_text(encoding="utf-8"))


def _base_layers() -> list[dict[str, Any]]:
    return [
        {"id": "layer_1", "name": "Lớp 1: Đất đắp / Sét dẻo mềm", "top_z": 0.0, "bottom_z": -2.4, "soil_type": "clay_soft", "color": [0.58, 0.44, 0.30, 1.0]},
        {"id": "layer_2", "name": "Lớp 2: Bùn sét hữu cơ yếu", "top_z": -2.4, "bottom_z": -6.8, "soil_type": "mud_soft", "color": [0.38, 0.34, 0.29, 1.0]},
        {"id": "layer_3", "name": "Lớp 3: Cát hạt trung bão hòa", "top_z": -6.8, "bottom_z": -9.8, "soil_type": "sand", "color": [0.76, 0.65, 0.42, 1.0]},
        {"id": "layer_4", "name": "Lớp 4: Sét cứng / Đá chịu lực", "top_z": -9.8, "bottom_z": -13.2, "soil_type": "bearing_rock", "color": [0.36, 0.39, 0.44, 1.0]},
    ]


def build_foundation_scenes() -> list[dict[str, Any]]:
    """Return list of {simulation_slug, spec, storyboard} dicts validated by JSON Schema for all 9 simulations."""
    scenes: list[dict[str, Any]] = [
        # 1. CH.1 THREE-PHASE SOIL & 4 FOUNDATION TYPES
        {
            "simulation_slug": "ch1-three-phase-soil-foundations",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch1_cau_tao_ba_pha_mong",
                "name": "Chương 1: Cấu tạo ba pha của đất & Truyền tải trọng các loại móng",
                "description": "Minh họa mẫu đất 3 pha (hạt khoáng rắn - nước lỗ rỗng - khí) cùng 4 loại móng điển hình: móng đơn, móng băng, móng bè BTCT và móng cọc ngàm tầng chịu lực.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 1",
                "section_ref": "Mục 1.1 – 1.3 — Đất nền & Các loại móng",
                "learning_objectives": [
                    "Phân biệt 3 pha cấu tạo của đất nền: pha rắn, pha lỏng và pha khí.",
                    "So sánh cơ chế truyền tải trọng của móng nông (đơn, băng, bè) và móng sâu (móng cọc)."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X", "origin_note": "Z=0 là cao trình mặt đất tự nhiên."},
                "dimensions": {"width_m": 18.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "three_phase_col", "name": "Cột thí nghiệm đất 3 pha", "category": "structure", "generator": "build_three_phase_column", "visible_from_stage": 1},
                    {"id": "foundation_compare", "name": "Tổ hợp 4 loại móng so sánh", "category": "structure", "generator": "generate_foundation", "visible_from_stage": 1},
                ],
                "materials": [
                    {"id": "Mat_FootingConcrete", "name": "Bê tông cốt thép móng", "base_color": [0.30, 0.32, 0.34, 1.0], "roughness": 0.76, "metallic": 0.02},
                ],
                "equipment": [{"name": "Mô hình đối chứng địa kỹ thuật"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Móng đơn + Móng băng + Móng bè lộ thép + Móng cọc ngàm đá"}],
                "cameras": [
                    {"id": "cam_main", "name": "Toàn cảnh 3 pha & 4 loại móng", "location": [1.5, -22.5, 4.2], "target": [-0.4, 1.0, -3.2], "lens_mm": 22},
                ],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.6, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Nhận diện đất 3 pha & Móng nông", "purpose": "Quan sát 3 pha hạt rắn - nước - khí và vùng truyền ứng suất dưới móng đơn, băng, bè.", "tasks": ["Kiểm tra tỷ phần 3 pha đất", "Quan sát ứng suất tiếp xúc dưới đáy móng nông"], "equipment_used": ["Trụ đất 3 pha"], "qc_checks": ["Độ rỗng e", "Độ bão hòa Sr"], "technical_notes": "Móng nông đặt trong tầng đất tốt phía trên.", "source_ref": "Chương 1", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Truyền tải trọng sâu qua Đài cọc ngàm tầng chịu lực", "purpose": "Hiểu ma sát thành và sức kháng mũi cọc xuyên qua bùn sét yếu xuống lớp cát/đá chịu lực.", "tasks": ["Theo dõi mũi tên truyền lực dọc thân cọc", "Đánh giá sức kháng mũi ở tầng sâu"], "equipment_used": ["Đài cọc 4 cọc"], "qc_checks": ["Độ sâu ngàm tầng chịu lực"], "technical_notes": "Tải trọng lớn hoặc nền đất mặt quá yếu phải chuyển sang móng sâu.", "source_ref": "Chương 1", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "three_phase_col", "type": "turntable"}],
                "labels": [{"id": "lbl_3p", "text": "Mẫu đất 3 pha (Rắn - Nước - Khí)", "anchor_position": [-7.0, 1.0, 2.5]}],
                "annotations": [],
                "principle_description": "Mô phỏng cấu trúc 3 pha đất nền và cơ chế phân bố tải trọng công trình xuống nền tự nhiên qua móng nông và móng cọc.",
                "input_parameters": {"void_ratio": 0.85, "pile_length_m": 9.4},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô hình trực quan sư phạm Chương 1, phục vụ giảng dạy nguyên lý truyền tải trọng.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 1"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 2. CH.2 PVD + PRELOADING
        {
            "simulation_slug": "ch2-pvd-preloading-vacuum",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch2_bac_tham_gia_tai",
                "name": "Thi công Bấc thấm (PVD) kết hợp Đệm cát & Gia tải trước",
                "description": "Minh họa mạng lưới bấc thấm thẳng đứng rút ngắn đường thoát nước lỗ rỗng trong lớp bùn sét yếu dưới tải trọng đắp gia tải.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 2",
                "section_ref": "Mục 2.2 — Bấc thấm & Cố kết",
                "learning_objectives": ["Hiểu cơ chế thoát nước lỗ rỗng ngang hướng tâm vào lõi bấc thấm."],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 16.0, "depth_m": 14.0, "height_m": 12.0},
                "objects": [{"id": "pvd_grid", "name": "Hệ lưới bấc thấm PVD", "category": "structure", "generator": "generate_vertical_drain_grid", "visible_from_stage": 1}],
                "materials": [{"id": "Mat_PVD_Band", "name": "Bấc thấm PVD", "base_color": [0.10, 0.56, 0.88, 1.0], "roughness": 0.5}],
                "equipment": [{"name": "Máy cắm bấc thấm cần dẫn mandrel"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Lưới PVD + Đệm cát + Đất đắp gia tải"}],
                "cameras": [{"id": "cam_main", "name": "Mặt cắt bấc thấm PVD", "location": [11.5, -24.0, 5.2], "target": [-0.8, 0.8, -1.2], "lens_mm": 19}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.4, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Trải lớp đệm cát & Cắm bấc thấm", "purpose": "Tạo tầng thoát nước ngang bề mặt và cắm bấc thấm theo lưới thiết kế.", "tasks": ["Rải đệm cát sạch dày 0.5m", "Dùng trục mandrel cắm bấc thấm xuyên lớp bùn yếu"], "equipment_used": ["Máy cắm bấc thấm"], "qc_checks": ["Khoảng cách lưới bấc thấm", "Chiều sâu cắm"], "technical_notes": "Đầu bấc nhô trên đệm cát 20-30cm.", "source_ref": "Chương 2", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Đắp gia tải từng đợt & Theo dõi cố kết", "purpose": "Tăng ứng suất hiệu quả, đẩy nhanh tốc độ lún cố kết.", "tasks": ["Đắp đất gia tải từng lớp kiểm soát", "Quan trắc lún & áp lực nước lỗ rỗng"], "equipment_used": ["Máy ủi", "Bàn đo lún"], "qc_checks": ["Tốc độ đắp gia tải không gây trượt trồi"], "technical_notes": "Kết hợp bài toán Hansbo kiểm tra khoảng cách bấc.", "source_ref": "Chương 2", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "pvd_grid", "type": "sequential_install"}],
                "labels": [{"id": "lbl_pvd", "text": "Bấc thấm thẳng đứng PVD", "anchor_position": [0.0, -2.0, -3.5]}],
                "annotations": [],
                "principle_description": "Rút ngắn đáng kể chiều dài đường thoát nước từ chiều dày tầng đất H sang nửa khoảng cách bấc R.",
                "input_parameters": {"spacing_m": 1.6, "drain_length_m": 8.0},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô phỏng trực quan trình tự bố trí lưới bấc và khối gia tải.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 2"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": {
                "schema_version": "1.0.0",
                "storyboard_id": "sb_ch2_bac_tham",
                "scene_id": "ch2_bac_tham_gia_tai",
                "title": "Nguyên lý Bấc thấm PVD & Đắp gia tải trước nền đất yếu",
                "video_type": "principle",
                "learning_objectives": ["Trực quan hóa sự hình thành lưới thoát nước thẳng đứng và đắp gia tải cố kết."],
                "source_references": ["Chương 2 — Giáo trình Công nghệ xử lý nền móng"],
                "target_audience": "Sinh viên Đại học Thủy lợi",
                "estimated_duration_sec": 4.0,
                "fps": 12,
                "scenes": [
                    {"order": 1, "stage_index": 1, "title": "Cắm lưới bấc thấm", "start_sec": 0.0, "end_sec": 2.0, "camera_id": "cam_main", "visible_objects": ["pvd_grid"], "motion_description": "Cắm tuần tự các dải bấc thấm PVD và trải tầng đệm cát", "narration_vi": "Cắm lưới bấc thấm thẳng đứng PVD xuyên qua lớp bùn sét yếu kết nối lên đệm cát thoát nước.", "subtitle_vi": "Cắm lưới bấc thấm thẳng đứng PVD & trải lớp đệm cát thoát nước."},
                    {"order": 2, "stage_index": 2, "title": "Đắp gia tải", "start_sec": 2.0, "end_sec": 4.0, "camera_id": "cam_main", "visible_objects": ["pvd_grid"], "motion_description": "Đắp đất gia tải tăng dần ứng suất gây thoát nước cố kết", "narration_vi": "Đắp đất gia tải trước từng đợt để ép nước lỗ rỗng thoát ra qua các bấc thấm.", "subtitle_vi": "Đắp gia tải từng đợt ép nước lỗ rỗng thoát qua bấc thấm."},
                ],
            },
        },
        # 3. CH.2 SOIL-CEMENT DSM (CDM) VS JET GROUTING
        {
            "simulation_slug": "ch2-soil-cement-dsm-vs-jet",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch2_coc_xi_mang_dat",
                "name": "Cọc xi măng đất: Khoan trộn sâu (CDM) vs Phụt vữa áp lực cao (Jet Grouting)",
                "description": "So sánh trực quan hai công nghệ gia cố đất yếu bằng xi măng: máy khoan trộn sâu trục đôi và hệ phụt vữa tia cao áp cùng trạm trộn vữa.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 2",
                "section_ref": "Mục 2.6 — Gia cố đất bằng chất kết dính",
                "learning_objectives": [
                    "Phân biệt cơ chế trộn cơ học (CDM/DSM) và cắt xói bằng tia vữa cao áp (Jet Grouting).",
                    "Nhận diện trạm trộn vữa xi măng và dãy cọc giao cắt."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "dsm_rig", "name": "Máy khoan trộn sâu trục đôi CDM", "category": "equipment", "generator": "build_dsm_rig", "visible_from_stage": 1},
                    {"id": "jet_rig", "name": "Máy phụt vữa áp lực cao Jet Grouting", "category": "equipment", "generator": "build_jet_grout_rig", "visible_from_stage": 1},
                ],
                "materials": [{"id": "Mat_SoilCement", "name": "Đất trộn xi măng đóng rắn", "base_color": [0.26, 0.36, 0.38, 1.0], "roughness": 0.72}],
                "equipment": [{"name": "Máy khoan trộn sâu CDM & Máy Jet Grouting & Trạm trộn"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Hàng cọc xi măng đất giao cắt & Cọc Jet Soilcrete"}],
                "cameras": [{"id": "cam_main", "name": "So sánh CDM và Jet Grouting", "location": [9.5, -24.0, 5.4], "target": [-0.2, 0.8, -0.8], "lens_mm": 19}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Khoan hạ cần trộn / Cần phụt & Bơm vữa từ trạm trộn", "purpose": "Đưa cánh trộn hoặc vòi phụt tới đáy tầng đất cần gia cố.", "tasks": ["Hạ cần trộn sâu qua bùn sét yếu", "Khởi động bơm vữa xi măng áp lực"], "equipment_used": ["Máy khoan trộn sâu CDM", "Trạm trộn vữa"], "qc_checks": ["Lưu lượng vữa", "Tốc độ hạ/rút cần"], "technical_notes": "Kiểm soát hàm lượng xi măng/m3 đất.", "source_ref": "Chương 2", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Xoay trộn tạo hàng cọc liên tục & Phụt tia cao áp", "purpose": "Hình thành tường cọc xi măng đất hoặc khối gia cố đồng nhất.", "tasks": ["Vừa xoay cánh vừa rút lên trộn đều xi măng", "Quay và rút cần Jet Grouting cắt xói mở rộng đường kính cọc"], "equipment_used": ["Máy Jet Grouting", "Vòi phụt cao áp"], "qc_checks": ["Cường độ nén nở hông qu", "Tính đồng nhất thân cọc"], "technical_notes": "Cọc Jet Grouting không bị hạn chế bởi công trình có tĩnh không thấp.", "source_ref": "Chương 2", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "dsm_rig", "type": "shaft_stroke"}],
                "labels": [{"id": "lbl_dsm", "text": "Khoan trộn sâu CDM", "anchor_position": [-3.6, 0.5, 4.2]}],
                "annotations": [],
                "principle_description": "Gia tăng cường độ chống cắt và giảm độ lún nền bằng cách trộn cơ học hoặc phụt tia xi măng trực tiếp vào đất yếu.",
                "input_parameters": {"cement_kg_m3": 180, "column_diameter_m": 0.8},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô phỏng đối chiếu thiết bị và cấu tạo thân cọc CDM với Jet Grouting.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 2"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 4. CH.2 DYNAMIC COMPACTION, VIBRATORY ROLLER & SAND/BAMBOO PILES
        {
            "simulation_slug": "ch2-other-soft-ground-methods",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch2_dam_nen_coc_cat_tre",
                "name": "Chương 2: Đầm nện sâu, Đệm thay thế nền & Cọc cát / Cọc tre tràm",
                "description": "Tổng hợp các giải pháp xử lý nền nông và trung bình: cầu trục thả quả đầm nện 15T tạo sóng nén sâu, lu rung đầm lớp đệm cát đá, cọc cát đầm chặt và cọc tre ngập dưới MNN.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 2",
                "section_ref": "Mục 2.1, 2.3, 2.4, 2.5 — Đầm nén, Thế nền, Cọc cát & Cọc tre",
                "learning_objectives": [
                    "Hiểu phạm vi ứng dụng và nguyên lý tác dụng xung kích của đầm nện sâu.",
                    "Nắm điều kiện bắt buộc: cọc tre/gỗ/tràm chỉ bền khi luôn ngập hoàn toàn dưới mực nước ngầm."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 18.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "dyn_rig", "name": "Cần trục đầm nện nặng", "category": "equipment", "generator": "build_dynamic_compaction_rig", "visible_from_stage": 1},
                    {"id": "vib_roller", "name": "Xe lu rung trên lớp đệm thế nền", "category": "equipment", "generator": "build_vibratory_roller", "visible_from_stage": 1},
                ],
                "materials": [{"id": "Mat_SandCushion", "name": "Đệm cát đá đầm chặt", "base_color": [0.54, 0.40, 0.18, 1.0], "roughness": 0.88}],
                "equipment": [{"name": "Cẩu đầm nện 15T & Xe lu rung 12T"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Hố đầm nện + Đệm thay thế + Cọc cát + Cọc tre ngập nước"}],
                "cameras": [{"id": "cam_main", "name": "Tổng hợp xử lý nền nông & trung bình", "location": [2.5, -24.5, 5.4], "target": [0.0, 0.8, -1.0], "lens_mm": 19}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Đào bóc đất yếu thay thế đệm & Đóng cọc cát/tre", "purpose": "Thay lớp yếu mặt bằng đệm đầm chặt và gia cố cọc tre dưới mực nước ngầm.", "tasks": ["Trải vải địa kỹ thuật & lu rung lớp đệm cát đá", "Hạ cọc cát và cọc tre dưới MNN"], "equipment_used": ["Xe lu rung", "Máy đóng cọc nhẹ"], "qc_checks": ["Độ chặt K >= 0.95", "Đầu cọc tre thấp hơn MNN min"], "technical_notes": "Cọc tre bị mục nhanh nếu đặt trong vùng mực nước dao động khô - ẩm.", "source_ref": "Chương 2", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Đầm nện sâu truyền xung nén & Đầm hoàn thiện bề mặt", "purpose": "Giảm hệ số rỗng đất rời/đất yếu nhờ năng lượng rơi tự do của quả đầm nặng.", "tasks": ["Nâng quả đầm 15T và thả rơi theo lưới điểm", "San phẳng hố đầm và lu rung lượt cuối"], "equipment_used": ["Cần trục đầm nện"], "qc_checks": ["Độ lún hố đầm sau nhát cuối", "Thí nghiệm xuyên SPT trước - sau"], "technical_notes": "Kiểm soát rung chấn đến công trình lân cận khi đầm nện.", "source_ref": "Chương 2", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "dyn_rig", "type": "tamper_drop"}],
                "labels": [{"id": "lbl_bamboo", "text": "Cọc tre luôn ngập dưới MNN", "anchor_position": [6.8, 0.6, -2.2]}],
                "annotations": [],
                "principle_description": "Nén chặt cơ học đất nền bằng năng lượng va đập/rung động kết hợp thay thế tầng mặt yếu và cọc vật liệu địa phương.",
                "input_parameters": {"tamper_ton": 15, "water_table_z": -2.0},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Trình bày tổng hợp 4 phương pháp Chương 2 trên cùng mặt cắt địa chất so sánh.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 2"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 5. CH.3 GROUT CURTAIN
        {
            "simulation_slug": "ch3-grout-curtain-sleeve-pipe",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch3_khoan_phut_man_chong_tham",
                "name": "Khoan phụt vữa tạo màn chống thấm dưới công trình thủy lợi",
                "description": "Minh họa đập trọng lực bê tông, hồ chứa thượng lưu, hành lang phụt vữa, hàng cọc vữa giao nhau tạo màn chống thấm, đường dòng thấm đi vòng và ống măng séc.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 3",
                "section_ref": "Mục 3.2 — Khoan phụt vữa chống thấm",
                "learning_objectives": ["Hiểu nguyên lý bịt kín khe nứt đá và lỗ rỗng cát sỏi tạo màn chống thấm."],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [{"id": "curtain_1", "name": "Đập bê tông & Màn chống thấm", "category": "structure", "generator": "generate_grout_curtain", "visible_from_stage": 1}],
                "materials": [{"id": "Mat_Grout_Column", "name": "Vữa xi măng đóng rắn", "base_color": [0.36, 0.66, 0.56, 1.0], "roughness": 0.7}],
                "equipment": [{"name": "Máy khoan phụt áp lực trên đỉnh đập & Trạm bơm vữa"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Đập trọng lực + Màn chống thấm giao cắt + Ống măng séc"}],
                "cameras": [{"id": "cam_main", "name": "Mặt cắt màn chống thấm", "location": [11.0, -24.5, 5.4], "target": [0.0, 0.8, -0.8], "lens_mm": 19}],
                "lighting": {"preset": "section_contrast", "sun_energy": 3.4, "ambient_strength": 0.85},
                "stages": [
                    {"step_index": 1, "title": "Khoan lỗ cấp I & Cấp II", "purpose": "Khoan phụt lỗ cách quãng trước khi khoan xen kẽ lấp kín.", "tasks": ["Khoan lỗ tạo đường phụt", "Rửa sạch khe nứt đá / lắp ống măng séc"], "equipment_used": ["Máy khoan phụt"], "qc_checks": ["Áp lực thí nghiệm ép nước Lu"], "technical_notes": "Tuân thủ nguyên tắc phụt lỗ thưa trước, dày sau.", "source_ref": "Chương 3", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Phụt vữa khép kín màn chống thấm", "purpose": "Các vùng khuếch tán vữa giao nhau tạo tường màn giảm hệ số thấm K.", "tasks": ["Bơm vữa từng đoạn từ dưới lên hoặc trên xuống", "Kiểm tra lỗ khoan kiểm nghiệm"], "equipment_used": ["Bơm vữa cao áp", "Tampon kép"], "qc_checks": ["Độ ngậm vữa", "Hệ số thấm sau phụt đạt chỉ tiêu"], "technical_notes": "Không tăng áp suất đột ngột gây nứt vỡ thủy lực tầng phủ.", "source_ref": "Chương 3", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "curtain_1", "type": "progressive_curtain"}],
                "labels": [{"id": "lbl_curtain", "text": "Màn chống thấm xi măng", "anchor_position": [0.0, -0.5, -4.0]}],
                "annotations": [],
                "principle_description": "Dùng áp lực bơm vữa điền đầy khe nứt/lỗ rỗng thành các cột giao cắt liên tục kéo dài đường thấm dưới đập.",
                "input_parameters": {"n_columns": 8, "spacing_m": 0.68},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô hình hóa dải màn chống thấm định tính theo giáo trình Chương 3.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 3"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 6. CH.4 BORED PILE CONSTRUCTION (ANCHOR PROJECT)
        {
            "simulation_slug": "ch4-bored-pile-construction",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch4_coc_khoan_nhoi",
                "name": "Thi công cọc khoan nhồi bê tông cốt thép (Cọc nhồi đường kính lớn)",
                "description": "Mô phỏng 3D đầy đủ 5 giai đoạn thi công cọc khoan nhồi bằng máy khoan gầu xoắn, ống vách thép giữ thành, lồng cốt thép, cẩu phục vụ, xe trộn bê tông và đổ bê tông qua ống Tremie.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 4",
                "section_ref": "Mục 4.2 — Thi công cọc khoan nhồi",
                "learning_objectives": [
                    "Hiểu cấu tạo hố khoan, ống vách thép (ống chống) và dung dịch giữ thành bentonite.",
                    "Nắm chắc trình tự: Hạ ống vách -> Khoan tạo lỗ -> Vệ sinh đáy hố khoan -> Hạ lồng thép -> Đổ bê tông rút ống Tremie."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X", "origin_note": "Z=0 là cao trình mặt đất tự nhiên."},
                "dimensions": {"width_m": 16.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "rig_rotary", "name": "Máy khoan xoay cần Kelly", "category": "equipment", "generator": "build_drilling_rig", "position": [-3.5, 0.4, 0.0], "visible_from_stage": 1},
                    {"id": "casing_1", "name": "Ống vách thép đầu cọc", "category": "structure", "generator": "generate_bored_pile", "visible_from_stage": 1},
                    {"id": "rebar_cage", "name": "Lồng cốt thép cọc nhồi", "category": "structure", "generator": "generate_rebar_cage", "visible_from_stage": 3},
                    {"id": "tremie_1", "name": "Ống dẫn vữa Tremie & Phễu đổ", "category": "structure", "generator": "generate_bored_pile", "visible_from_stage": 4},
                ],
                "materials": [
                    {"id": "Mat_Steel_Casing", "name": "Thép ống vách", "base_color": [0.82, 0.35, 0.08, 1.0], "roughness": 0.38, "metallic": 0.75},
                    {"id": "Mat_Concrete", "name": "Bê tông mác cao", "base_color": [0.64, 0.66, 0.68, 1.0], "roughness": 0.78, "metallic": 0.02},
                ],
                "equipment": [{"name": "Máy khoan xoay bánh xích"}, {"name": "Cần trục xích & Xe trộn bê tông"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Cọc khoan nhồi D1000 L=12m"}],
                "cameras": [
                    {"id": "cam_main", "name": "Toàn cảnh mặt cắt thi công", "location": [11.0, -25.0, 5.4], "target": [-0.5, 0.5, -0.6], "lens_mm": 19},
                    {"id": "cam_detail", "name": "Cận cảnh phễu Tremie", "location": [6.5, -7.5, 3.5], "target": [0.0, 0.0, 0.5], "lens_mm": 35},
                ],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Định vị & Hạ ống vách thép", "purpose": "Ổn định miệng hố khoan, chống sạt lở tầng đất mặt và dẫn hướng cần khoan.", "tasks": ["Định vị tim cọc", "Hạ ống vách sâu 3.2m"], "equipment_used": ["Máy khoan xoay", "Ống vách thép"], "qc_checks": ["Độ thẳng đứng <= 1%", "Sai số tim cọc"], "technical_notes": "Giữ mực dung dịch cao hơn MNN.", "source_ref": "Chương 4 — Mục 4.2", "frame_start": 1, "frame_end": 12},
                    {"step_index": 2, "title": "Khoan tạo lỗ & Giữ thành", "purpose": "Đưa gầu khoan xuống tầng đất chịu lực đồng thời cấp dung dịch giữ thành.", "tasks": ["Khoan xoay cần Kelly", "Kiểm tra độ sâu & mùn khoan"], "equipment_used": ["Cần Kelly", "Gầu khoan xoay"], "qc_checks": ["Độ sâu mũi khoan", "Tỷ trọng dung dịch"], "technical_notes": "Tránh rút gầu quá nhanh gây hiệu ứng piston hút sụt thành.", "source_ref": "Chương 4 — Mục 4.2", "frame_start": 13, "frame_end": 24},
                    {"step_index": 3, "title": "Vệ sinh đáy & Hạ lồng thép", "purpose": "Loại bỏ mùn lắng đáy hố khoan và đặt khung cốt thép chịu lực.", "tasks": ["Thổi rửa đáy hố khoan", "Cẩu nối hạ lồng thép"], "equipment_used": ["Lồng thép D1000", "Cẩu phục vụ"], "qc_checks": ["Chiều dày cặn lắng", "Chiều dày lớp bảo vệ"], "technical_notes": "Gắn con kê định tâm dọc theo lồng thép.", "source_ref": "Chương 4 — Mục 4.2", "frame_start": 25, "frame_end": 36},
                    {"step_index": 4, "title": "Lắp đặt ống đổ bê tông Tremie", "purpose": "Dẫn bê tông trực tiếp xuống đáy hố khoan mà không bị phân tầng hay lẫn dung dịch.", "tasks": ["Lắp từng đốt ống kín nước", "Đặt nút cầu cách ly trước mẻ đầu"], "equipment_used": ["Ống Tremie D219", "Phễu tiếp bê tông"], "qc_checks": ["Độ kín khớp nối ren", "Khoảng hở đáy ống 20-30cm"], "technical_notes": "Mẻ bê tông đầu phải đủ dâng ngập chân ống tối thiểu 1.5m.", "source_ref": "Chương 4 — Mục 4.2", "frame_start": 37, "frame_end": 44},
                    {"step_index": 5, "title": "Đổ bê tông liên tục & Rút dần ống", "purpose": "Đẩy dung dịch giữ thành trào lên trên, tạo thân cọc đặc chắc.", "tasks": ["Đổ bê tông liên tục", "Cắt dần các đốt ống trên khi dâng cao"], "equipment_used": ["Xe trộn bê tông", "Ống Tremie"], "qc_checks": ["Độ sụt 18-22cm", "Chiều sâu ngập ống > 2m"], "technical_notes": "Tuyệt đối không rút đầu ống Tremie lên trên mặt bê tông khi đang đổ.", "source_ref": "Chương 4 — Mục 4.2", "frame_start": 45, "frame_end": 60},
                ],
                "animations": [{"target": "kelly_bar", "type": "vertical_stroke"}, {"target": "rebar_cage", "type": "lowering"}, {"target": "concrete", "type": "rising_pour"}],
                "labels": [
                    {"id": "lbl_casing", "text": "Ống vách thép (Casing)", "anchor_position": [0.8, 0.0, 0.4]},
                    {"id": "lbl_cage", "text": "Lồng cốt thép", "anchor_position": [0.6, 0.0, -4.5]},
                    {"id": "lbl_tremie", "text": "Ống Tremie & Phễu đổ", "anchor_position": [0.5, 0.0, 2.2]},
                ],
                "annotations": [],
                "principle_description": "Thay thế đất yếu bằng bê tông đổ tại chỗ trong hố khoan giữ ổn định bằng ống vách và dung dịch khoan.",
                "input_parameters": {"pile_diameter_m": 1.0, "pile_length_m": 12.0, "casing_length_m": 3.2},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô phỏng trình tự hình học phục vụ trực quan; kích thước máy và ống đơn giản hóa theo tỷ lệ giảng dạy.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 4 — Mục 4.2"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": {
                "schema_version": "1.0.0",
                "storyboard_id": "sb_ch4_coc_khoan_nhoi",
                "scene_id": "ch4_coc_khoan_nhoi",
                "title": "Quy trình 5 bước thi công Cọc khoan nhồi trên nền đất yếu ngập nước",
                "video_type": "sequence",
                "learning_objectives": ["Nắm vững công nghệ giữ thành hố khoan và nguyên tắc rút ống Tremie không gây đứt gãy thân cọc."],
                "source_references": ["Chương 4 — Giáo trình Công nghệ xử lý nền móng (TLU)"],
                "target_audience": "Sinh viên ngành Kỹ thuật Xây dựng & Công trình Thủy",
                "estimated_duration_sec": 7.5,
                "fps": 12,
                "scenes": [
                    {"order": 1, "stage_index": 1, "title": "Hạ ống vách", "start_sec": 0.0, "end_sec": 1.5, "camera_id": "cam_main", "visible_objects": ["rig_rotary", "casing_1"], "motion_description": "Hạ ống vách thép giữ ổn định lớp đất mặt", "narration_vi": "Giai đoạn 1: Định vị tim cọc và hạ ống vách thép bảo vệ miệng hố khoan.", "subtitle_vi": "Giai đoạn 1: Hạ ống vách thép bảo vệ miệng hố khoan."},
                    {"order": 2, "stage_index": 2, "title": "Khoan tạo lỗ", "start_sec": 1.5, "end_sec": 3.0, "camera_id": "cam_main", "visible_objects": ["rig_rotary"], "motion_description": "Cần Kelly hạ gầu xoắn khoan qua lớp bùn yếu tới tầng chịu lực", "narration_vi": "Giai đoạn 2: Khoan tạo lỗ bằng gầu xoay đồng thời bơm dung dịch giữ thành hố khoan.", "subtitle_vi": "Giai đoạn 2: Khoan tạo lỗ tới tầng chịu lực & giữ thành bằng dung dịch."},
                    {"order": 3, "stage_index": 3, "title": "Hạ lồng thép", "start_sec": 3.0, "end_sec": 4.5, "camera_id": "cam_main", "visible_objects": ["rebar_cage"], "motion_description": "Thổi rửa đáy hố khoan và hạ lồng cốt thép", "narration_vi": "Giai đoạn 3: Thổi rửa cặn lắng đáy hố và hạ lồng cốt thép đúng cao trình thiết kế.", "subtitle_vi": "Giai đoạn 3: Thổi rửa đáy hố khoan và hạ lồng cốt thép."},
                    {"order": 4, "stage_index": 4, "title": "Lắp ống Tremie", "start_sec": 4.5, "end_sec": 5.5, "camera_id": "cam_main", "visible_objects": ["tremie_1"], "motion_description": "Đưa ống Tremie kín nước chạm cách đáy hố 20-30cm", "narration_vi": "Giai đoạn 4: Lắp dựng ống đổ bê tông Tremie có phễu chứa bên trên.", "subtitle_vi": "Giai đoạn 4: Lắp ống Tremie kín nước cách đáy 20–30 cm."},
                    {"order": 5, "stage_index": 5, "title": "Đổ bê tông", "start_sec": 5.5, "end_sec": 7.5, "camera_id": "cam_main", "visible_objects": ["tremie_1", "concrete"], "motion_description": "Bê tông dâng từ dưới lên đẩy dung dịch khoan trào ra ngoài", "narration_vi": "Giai đoạn 5: Đổ bê tông liên tục từ đáy lên, luôn giữ chân ống ngập sâu tối thiểu 2 mét trong bê tông.", "subtitle_vi": "Giai đoạn 5: Đổ bê tông liên tục, luôn giữ đầu ống Tremie ngập trong bê tông."},
                ],
            },
        },
        # 7. CH.4 PRECAST DRIVEN, STATIC PRESSED & STEEL PILES
        {
            "simulation_slug": "ch4-precast-driven-press-steel",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch4_coc_duc_san_ep_dong",
                "name": "Chương 4: Cọc BTCT đúc sẵn (Đóng búa diesel / Ép tĩnh) & Cọc thép",
                "description": "So sánh dàn máy đóng cọc búa diesel hạ cọc vuông BTCT có bản mã nối cọc với robot ép tĩnh cọc ly tâm ứng lực trước (PHC) mang đối trọng và cọc thép hình H.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 4",
                "section_ref": "Mục 4.1 & 4.3 — Hạ cọc đúc sẵn & Cọc thép",
                "learning_objectives": [
                    "Phân biệt ưu nhược điểm của phương pháp đóng búa diesel và ép cọc tĩnh trong khu đô thị.",
                    "Nhận diện chi tiết nối cọc bằng bản mã hàn và mũi cọc thép."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 17.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "diesel_driver", "name": "Dàn đóng cọc búa diesel", "category": "equipment", "generator": "build_pile_driver_rig", "visible_from_stage": 1},
                    {"id": "static_press", "name": "Robot ép cọc tĩnh đối trọng", "category": "equipment", "generator": "build_static_pile_press", "visible_from_stage": 1},
                ],
                "materials": [{"id": "Mat_PrecastPile", "name": "Cọc BTCT đúc sẵn", "base_color": [0.36, 0.37, 0.39, 1.0], "roughness": 0.72}],
                "equipment": [{"name": "Búa đóng diesel trên cần dẫn & Robot ép cọc tĩnh"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Cọc vuông BTCT nối bản mã + Cọc tròn ly tâm PHC + Cọc thép H"}],
                "cameras": [{"id": "cam_main", "name": "Đối chiếu Đóng cọc và Ép tĩnh", "location": [8.5, -25.0, 5.2], "target": [-0.6, 0.5, -0.4], "lens_mm": 19}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Cẩu dựng đoạn cọc mũi & Kiểm tra độ thẳng đứng", "purpose": "Định vị cọc theo tim móng, kiểm tra sai lệch hai phương vuông góc bằng máy kinh vĩ.", "tasks": ["Cẩu đoạn cọc C1 lắp vào mũ cọc / ngàm kẹp", "Căn chỉnh phương thẳng đứng"], "equipment_used": ["Máy đóng cọc / Robot ép cọc"], "qc_checks": ["Độ lệch tim", "Độ nghiêng <= 1%"], "technical_notes": "Kiểm tra áp lực đồng hồ dầu kích ép từng đoạn 1m.", "source_ref": "Chương 4", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Hàn nối bản mã & Hạ cọc đạt độ chối / lực ép thiết kế", "purpose": "Nối tiếp các đốt cọc đảm bảo đồng trục và đạt độ chối hoặc P_ep max.", "tasks": ["Làm sạch mặt bích, hàn đối xứng 4 cạnh bản mã nối", "Đóng hoặc ép tới cao trình thiết kế / chối"], "equipment_used": ["Máy hàn nối", "Kích thủy lực"], "qc_checks": ["Kiểm tra đường hàn nối cọc", "Độ chối e (đóng) hoặc áp lực P_ep min-max"], "technical_notes": "Cẩn trọng hiện tượng chối giả trong tầng cát chặt bão hòa.", "source_ref": "Chương 4", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "diesel_driver", "type": "hammer_blows"}],
                "labels": [{"id": "lbl_splice", "text": "Bản mã hàn nối cọc", "anchor_position": [-3.3, 0.0, -2.1]}],
                "annotations": [],
                "principle_description": "Hạ cọc chế tạo sẵn vào nền đất bằng năng lượng va đập động (búa diesel) hoặc lực nén tĩnh phản lực đối trọng.",
                "input_parameters": {"pile_size_mm": 400, "press_force_ton": 180},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô hình hóa thiết bị và khớp nối cọc phục vụ trực quan bài giảng Chương 4.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 4"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 8. CH.5 DEEP EXCAVATION & URBAN RETAINING WALL
        {
            "simulation_slug": "ch5-deep-excavation-urban",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch5_ho_mong_he_chong_do",
                "name": "Bảo vệ hố móng đô thị: Cừ thép, Hệ giằng chống ngang & Neo đất",
                "description": "Mô phỏng mặt bằng công trường đô thị sát nhà dân 4 tầng, mực nước ngầm cao với tường cừ thép Larsen, tường barrette, giằng chống ngang H, neo đất và máy đào dưới đáy hố.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 5",
                "section_ref": "Mục 5.2 & Tình huống cuối Chương 5",
                "learning_objectives": ["Nhận diện cấu tạo hệ tường chắn cừ thép, dầm văng, thanh chống ngang và neo đất bảo vệ công trình lân cận."],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 20.0, "depth_m": 16.0, "height_m": 13.0},
                "objects": [{"id": "exc_system", "name": "Hố móng chống đỡ cừ thép", "category": "structure", "generator": "generate_excavation", "visible_from_stage": 1}],
                "materials": [{"id": "Mat_SheetPile", "name": "Cừ thép Larsen", "base_color": [0.32, 0.37, 0.44, 1.0], "roughness": 0.4, "metallic": 0.82}],
                "equipment": [{"name": "Máy ép/rung cừ thép, Máy đào & Máy khoan neo"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "Tường cừ thép Larsen + Hệ thanh chống hình chữ H + Neo đất"}],
                "cameras": [{"id": "cam_main", "name": "Toàn cảnh hố móng đô thị", "location": [13.5, -22.5, 9.2], "target": [-1.2, 0.8, 0.2], "lens_mm": 18}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.5, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Đóng/ép tường cừ vây kín hố móng", "purpose": "Ngăn đất lở và cắt dòng nước ngầm chảy vào hố đào.", "tasks": ["Ép tĩnh cừ thép hạn chế rung gần nhà dân kề bên", "Khóa khớp góc kín"], "equipment_used": ["Máy ép cừ tĩnh"], "qc_checks": ["Độ nghiêng tường cừ", "Quan trắc rung chấn nhà lân cận"], "technical_notes": "Ưu tiên ép tĩnh thay cho đóng rung khi sát nhà cũ.", "source_ref": "Chương 5", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Đào phân lớp & Lắp hệ giằng chống + Neo đất", "purpose": "Khống chế chuyển vị ngang tường vây không làm nứt lún nhà kế bên.", "tasks": ["Đào lớp đất tầng 1 và lắp dầm văng - chống ngang", "Khoan tạo neo đất dự ứng lực tầng sâu"], "equipment_used": ["Máy đào", "Kích căng neo"], "qc_checks": ["Chuyển vị đỉnh tường vây (Inclinometer)", "Độ lún nền nhà lân cận"], "technical_notes": "Không đào vượt cao độ cho phép trước khi lắp xong hệ chống.", "source_ref": "Chương 5", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "exc_system", "type": "staged_strut"}],
                "labels": [{"id": "lbl_wall", "text": "Tường cừ thép & Thanh chống", "anchor_position": [-3.8, 0.0, -1.0]}],
                "annotations": [],
                "principle_description": "Kết hợp tường chắn cừ cắm sâu qua tầng thấm và hệ chống/neo giữ ổn định cân bằng áp lực đất nước.",
                "input_parameters": {"excavation_depth_m": 6.0, "width_m": 7.6},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô hình minh họa trực quan bài toán hố móng đô thị Chương 5; việc chọn thiết kế an toàn đòi hỏi hồ sơ khảo sát đầy đủ.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 5"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
        # 9. CH.6 BIM 4D PHASED CONSTRUCTION, CLASH DETECTION & IOT DIGITAL TWIN
        {
            "simulation_slug": "ch6-bim4d-iot-digital-twin",
            "spec": {
                "schema_version": "1.0.0",
                "scene_id": "ch6_bim_4d_digital_twin",
                "name": "Chương 6: Mô hình BIM 4D, Clash Detection & Digital Twin Quan trắc IoT",
                "description": "Thể hiện 3 phân kỳ tiến độ thi công 4D trên mặt bằng móng (hoàn thiện, lắp thép ván khuôn, mô hình dự kiến BIM), cảnh báo xung đột đường ống ngầm và mạng cảm biến Inclinometer/Piezometer/LoRaWAN năng lượng mặt trời.",
                "book_id": "cong-nghe-xu-ly-nen-mong",
                "chapter_ref": "Chương 6",
                "section_ref": "Mục 6.1 – 6.4 — BIM 4D, IoT & Digital Twin",
                "learning_objectives": [
                    "Hiểu cách liên kết tiến độ thời gian vào mô hình BIM 3D (BIM 4D) và phát hiện xung đột (Clash Detection) trước thi công.",
                    "Nhận diện vai trò hệ cảm biến địa kỹ thuật IoT theo dõi lún, nghiêng và áp lực nước lỗ rỗng."
                ],
                "units": "meters",
                "coordinate_system": {"up_axis": "Z", "right_axis": "X"},
                "dimensions": {"width_m": 18.0, "depth_m": 14.0, "height_m": 14.0},
                "objects": [
                    {"id": "bim4d_site", "name": "Công trường BIM 4D & Trạm IoT", "category": "sensor", "generator": "build_bim4d_iot_site", "visible_from_stage": 1},
                ],
                "materials": [{"id": "Mat_BIM_Ghost", "name": "Khối BIM 4D dự kiến", "base_color": [0.06, 0.58, 0.92, 0.44], "roughness": 0.18}],
                "equipment": [{"name": "Trạm quan trắc tự động Inclinometer / Piezometer / Solar LoRaWAN"}],
                "geology_layers": _base_layers(),
                "structural_elements": [{"name": "3 phân đoạn đài cọc theo tiến độ 4D + Giao cắt đường ống hạ tầng"}],
                "cameras": [{"id": "cam_main", "name": "Tổng quan BIM 4D & Mạng IoT", "location": [10.0, -23.5, 5.8], "target": [0.2, 1.0, -0.8], "lens_mm": 19}],
                "lighting": {"preset": "studio_daylight", "sun_energy": 3.6, "ambient_strength": 0.9},
                "stages": [
                    {"step_index": 1, "title": "Phối hợp mô hình BIM 3D/4D & Kiểm tra xung đột", "purpose": "Phát hiện sớm va chạm giữa đài móng/cọc dự kiến và tuyến ống hạ tầng ngầm trước khi khoan.", "tasks": ["Liên kết tiến độ WBS với khối đài cọc 4D", "Chạy Clash Detection xử lý va chạm tuyến ống"], "equipment_used": ["Mô hình phối hợp BIM 4D"], "qc_checks": ["Báo cáo xung đột #CR-04 đã xử lý"], "technical_notes": "Số liệu cảm biến trong bài tập là dữ liệu minh họa giáo dục, không thay thế quan trắc hiện trường.", "source_ref": "Chương 6", "frame_start": 1, "frame_end": 18},
                    {"step_index": 2, "title": "Đồng bộ dữ liệu quan trắc IoT lên Digital Twin", "purpose": "Theo dõi diễn biến chuyển vị ngang, mực nước ngầm và độ lún trong suốt quá trình thi công.", "tasks": ["Thu thập dữ liệu Inclinometer & Piezometer", "Đối chiếu ngưỡng cảnh báo trên bảng điều khiển Digital Twin"], "equipment_used": ["Cảm biến Inclinometer", "Trạm LoRaWAN"], "qc_checks": ["Ngưỡng cảnh báo cấp 1/2/3"], "technical_notes": "Cảnh báo vượt ngưỡng cần kiểm tra lại thiết bị đo và hiện trường ngay.", "source_ref": "Chương 6", "frame_start": 19, "frame_end": 36},
                ],
                "animations": [{"target": "bim4d_site", "type": "clash_pulse"}],
                "labels": [{"id": "lbl_clash", "text": "Cảnh báo Clash xung đột ống ngầm", "anchor_position": [3.4, 0.35, -2.9]}],
                "annotations": [],
                "principle_description": "Số hóa vòng đời thi công nền móng qua liên kết BIM 4D tiến độ, phát hiện xung đột hình học và truyền dữ liệu cảm biến IoT thời gian thực.",
                "input_parameters": {"progress_pct": 65, "sensors_online": 6},
                "simulation_level": 1,
                "simplification_note": "Cấp 1 — Mô phỏng minh họa BIM 4D & cảm biến IoT phục vụ học tập Chương 6; chuỗi dữ liệu hiển thị mang tính giảng dạy.",
                "source_info": {"textbook": "Giáo trình Công nghệ xử lý nền móng (TLU)", "pages_or_sections": "Chương 6"},
                "review_status": "approved",
                "output_formats": ["blend", "glb", "png_frames", "mp4", "webp_preview", "webp_thumb"],
            },
            "storyboard": None,
        },
    ]

    from blender.scene_templates.extended_scenes import build_extended_scenes
    from blender.scene_templates.part2_scenes import build_part2_scenes
    scenes.extend(build_extended_scenes(_base_layers()))
    scenes.extend(build_part2_scenes(_base_layers()))

    for item in scenes:
        jsonschema.validate(instance=item["spec"], schema=SCENE_SCHEMA)
        if item.get("storyboard"):
            jsonschema.validate(instance=item["storyboard"], schema=STORYBOARD_SCHEMA)
    return scenes
