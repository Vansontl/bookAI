"""Smart Classroom Engine V3.1 — Multi-Chapter LessonScripts, Synchronized Events & Simulation Manifests."""
from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.models import (
    AnimationClip,
    Book,
    BookVersion,
    Chapter,
    Figure,
    LessonSegment,
    LessonTimelineEvent,
    LessonVersion,
    Simulation,
    SimulationManifest,
    SmartLesson,
)
from services.avatar_runtime.playback_manifest import build_and_store_sync_manifest

VALID_TIMELINE_EVENTS = {
    "OPEN_BOOK_PAGE",
    "HIGHLIGHT_TEXT",
    "SHOW_IMAGE",
    "SHOW_FORMULA",
    "OPEN_SIMULATION",
    "SET_SIMULATION_STAGE",
    "SET_CAMERA",
    "FOCUS_OBJECT",
    "PLAY_VIDEO",
    "PAUSE_VIDEO",
    "ASK_QUESTION",
    "WAIT_FOR_RESPONSE",
    "SHOW_HINT",
    "RESUME_LESSON",
}

V31_SEED_CHANGELOG = "Khởi tạo bài giảng V3.1 chuẩn hóa trang SGK"


def _flagship_ch4_segments() -> list[dict[str, Any]]:
    """Canonical Ch.4 Mục 4.2 Cọc khoan nhồi 6-segment/9-stage interactive LessonScript."""
    return [
        {
            "segment_index": 1,
            "title": "Tổng quan & Định vị tim cọc — Hạ ống vách",
            "start_sec": 0.0,
            "end_sec": 14.0,
            "narration_text": "Chào mừng các bạn đến với bài giảng thông minh Chương 4 Mục 4.2: Công nghệ thi công cọc khoan nhồi BTCT. Đầu tiên là công tác định vị tim cọc bằng máy toàn đạc và hạ ống vách dẫn hướng cao hơn mặt đất 15 cm để giữ ổn định miệng hố khoan.",
            "page_number": 184,
            "highlight_target": {"section": "4.2.4", "keywords": ["ống vách", "định vị", "cọc khoan nhồi"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 1,
            "camera_preset": "overview",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.4–4.2.6 (PDF tr. 184–191)",
        },
        {
            "segment_index": 2,
            "title": "Khoan tạo lỗ & Dung dịch Bentonite giữ thành",
            "start_sec": 14.0,
            "end_sec": 29.0,
            "narration_text": "Giai đoạn 2: Máy khoan xoay cần Kelly hạ gầu xoắn khoan qua các lớp đất yếu đến tầng chịu lực ở độ sâu thiết kế. Dung dịch Bentonite duy trì cột áp thủy tĩnh cao hơn mực nước ngầm để chống sập vách hố khoan.",
            "page_number": 188,
            "highlight_target": {"section": "4.2.5", "keywords": ["Bentonite", "cần Kelly", "khoan"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 2,
            "camera_preset": "front",
            "avatar_state": "presenting",
            "source_ref": "Chương 4 — Mục 4.2.5 (PDF tr. 188)",
        },
        {
            "segment_index": 3,
            "title": "Thổi rửa & Vệ sinh đáy hố khoan",
            "start_sec": 29.0,
            "end_sec": 43.0,
            "narration_text": "Giai đoạn 3: Sau khi đạt cao trình đáy hố, tiến hành thổi rửa tuần hoàn dung dịch qua máy tách cát để loại bỏ lớp mùn lắng. Đây là yếu tố quyết định sức kháng mũi của cọc nhồi.",
            "page_number": 192,
            "highlight_target": {"section": "4.2.6", "keywords": ["thổi rửa", "mùn", "vệ sinh"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 3,
            "camera_preset": "section",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.6 (PDF tr. 192)",
        },
        {
            "segment_index": 4,
            "title": "Hạ lồng cốt thép D1000 & Kiểm tra tương tác",
            "start_sec": 43.0,
            "end_sec": 59.0,
            "narration_text": "Giai đoạn 4: Cần trục bánh xích cẩu lắp lồng cốt thép có gắn các bánh con kê bê tông định tâm và 3 ống siêu âm. Theo bạn, vai trò chính của con kê bê tông dọc lồng thép là gì?",
            "page_number": 195,
            "highlight_target": {"section": "4.2.6", "keywords": ["cốt thép", "con kê", "siêu âm"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 3,
            "camera_preset": "section",
            "avatar_state": "questioning",
            "question_prompt": "Vì sao phải lắp con kê bê tông quanh chu vi lồng cốt thép cọc khoan nhồi trước khi hạ?",
            "pause_for_question": True,
            "source_ref": "Chương 4 — Mục 4.2.6 (PDF tr. 195)",
        },
        {
            "segment_index": 5,
            "title": "Lắp ống Tremie & Đổ bê tông liên tục dưới nước",
            "start_sec": 59.0,
            "end_sec": 77.0,
            "narration_text": "Giai đoạn 5 và 6: Lắp đặt ống đổ bê tông Tremie kín nước cách đáy hố 20 đến 30 cm, đặt nút cao su cách ly tại phễu. Đổ bê tông độ sụt 18–22 cm liên tục từ đáy lên, luôn giữ chân ống Tremie ngập sâu trong bê tông tối thiểu 2 mét khi rút đốt.",
            "page_number": 199,
            "highlight_target": {"section": "4.2.6", "keywords": ["Tremie", "bê tông", "ống đổ"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 4,
            "camera_preset": "front",
            "avatar_state": "presenting",
            "source_ref": "Chương 4 — Mục 4.2.6–4.2.7 (PDF tr. 199)",
        },
        {
            "segment_index": 6,
            "title": "Hoàn thiện đầu cọc & Kiểm tra chất lượng (Siêu âm CSL / PIT)",
            "start_sec": 77.0,
            "end_sec": 95.0,
            "narration_text": "Cuối cùng, rút ống vách bảo vệ và nghiệm thu chất lượng thân cọc bằng phương pháp siêu âm xuyên cọc qua các ống đặt sẵn và thí nghiệm biến dạng nhỏ PIT để phát hiện kịp thời các khuyết tật thắt cổ cọc hoặc rỗ tổ ong.",
            "page_number": 203,
            "highlight_target": {"section": "4.2.7.3", "keywords": ["siêu âm", "kiểm tra", "chất lượng"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 5,
            "camera_preset": "overview",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.7–4.2.8 (PDF tr. 203–208)",
        },
    ]


def _chapter_seed_blueprints() -> list[dict[str, Any]]:
    """18 curated SmartLessons covering key sections of all 6 Chapters anchored to real DB PDF pages."""
    return [
        # --- CHƯƠNG 1 (tr. 1-25) ---
        {
            "slug": "ch1-cau-tao-dat-va-chon-mong",
            "chapter_number": 1,
            "title": "Chương 1 (1.1–1.2): Cấu tạo 3 pha của đất & Phân biệt Nền yếu / Nền thấm",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 210,
            "objectives": [
                "Hiểu rõ mối quan hệ thể 3 pha (hạt rắn, nước, khí) và ảnh hưởng của độ rỗng, độ ẩm.",
                "Phân biệt nền đất yếu (chống lún/trượt) và nền thấm mạnh (chống thấm/xói ngầm).",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Mô hình cấu tạo ba pha của đất",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Mỗi phân tố đất tự nhiên gồm 3 pha: pha rắn là hạt khoáng vật chịu lực chính, pha lỏng là nước trong lỗ rỗng và pha khí. Tỷ lệ độ rỗng e và độ ẩm w quy định trực tiếp tính nén lún và tính thấm của nền công trình.",
                    "page_number": 2,
                    "highlight_target": {"section": "1.1.2", "keywords": ["ba pha", "Pha rắn", "Pha lỏng"]},
                    "simulation_slug": "ch1-three-phase-soil-foundations",
                    "simulation_stage": 1,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 1 — Mục 1.1.2, Hình 1.1 (PDF tr. 2)",
                },
                {
                    "segment_index": 2,
                    "title": "Phân biệt nền đất yếu & nền thấm",
                    "start_sec": 22.0,
                    "end_sec": 44.0,
                    "narration_text": "Nền đất yếu có hệ số rỗng lớn e trên 1,0, sức chịu nén đặc trưng qu dưới 100 kN/m² và độ lún lớn kéo dài. Ngược lại, nền thấm mạnh gồm cát vừa đến sỏi cuội có K lớn hơn 10 mũ trừ 3 cm/s dễ gây mất nước và xói ngầm.",
                    "page_number": 10,
                    "highlight_target": {"section": "1.2.2", "keywords": ["Nền yếu", "hệ số rỗng", "nền thấm"]},
                    "simulation_slug": "ch1-weak-vs-permeable-soil",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "presenting",
                    "question_prompt": "Khi gặp tầng bùn sét bão hòa nước có độ ẩm tự nhiên cao hơn giới hạn chảy, mục tiêu xử lý chính là giảm lún hay giảm thấm?",
                    "pause_for_question": True,
                    "source_ref": "Chương 1 — Mục 1.2.2 (PDF tr. 9–12)",
                },
            ],
        },
        {
            "slug": "ch1-phan-loai-dat-phan-cap",
            "chapter_number": 1,
            "title": "Chương 1 (1.1.3–1.1.4): Thành phần hạt, Độ sệt & Phân cấp đất đá thi công",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 180,
            "objectives": [
                "Đọc và diễn giải đường cong thành phần hạt Hình 1.2.",
                "Phân biệt đất rời và đất dính theo chỉ số dẻo Ip và độ sệt Is.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Đặc trưng thành phần hạt & Đường cong cấp phối",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Thành phần hạt là căn cứ phân chia đất hạt thô (cuội, sỏi, cát) và đất hạt mịn (bụi, sét). Hình dạng đường cong cấp phối hạt giúp đánh giá đất cấp phối tốt hay đồng nhất khi lựa chọn công nghệ đầm chặt hay phụt vữa.",
                    "page_number": 4,
                    "highlight_target": {"section": "1.1.3.3", "keywords": ["thành phần hạt", "cấp phối"]},
                    "simulation_slug": "ch1-three-phase-soil-foundations",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 1 — Mục 1.1.3.3, Hình 1.2 (PDF tr. 4)",
                },
                {
                    "segment_index": 2,
                    "title": "Phân cấp đất đá trong thi công nền móng",
                    "start_sec": 22.0,
                    "end_sec": 42.0,
                    "narration_text": "Phân cấp đất đá theo độ khó đào bới quyết định trực tiếp việc chọn thiết bị đào, máy khoan xoay gầu đất hay mũi khoan đá trong thi công cọc và hố móng.",
                    "page_number": 6,
                    "highlight_target": {"section": "1.1.4", "keywords": ["Phân cấp đất đá", "thi công"]},
                    "simulation_slug": "ch1-shallow-foundations-stress",
                    "simulation_stage": 1,
                    "camera_preset": "front",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 1 — Mục 1.1.4 (PDF tr. 6)",
                },
            ],
        },
        {
            "slug": "ch1-mong-nong-va-mong-coc",
            "chapter_number": 1,
            "title": "Chương 1 (1.3): Giải pháp Móng nông, Móng sâu & Nguyên tắc lựa chọn móng",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 480,
            "objectives": [
                "So sánh cơ chế truyền tải trọng của móng đơn, móng băng, móng bè và móng cọc.",
                "Vận dụng 3 nhóm yếu tố địa chất, tải trọng công trình và điều kiện thủy văn để chọn móng.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Các loại móng nông: Móng đơn, Móng băng, Móng bè",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Khi lớp đất tốt nằm nông, móng đơn, móng băng một hoặc hai phương và móng bè truyền trực tiếp tải trọng cột tường qua đáy móng xuống nền đất.",
                    "page_number": 15,
                    "highlight_target": {"section": "1.3.3.1", "keywords": ["Móng băng", "một phương", "móng"]},
                    "simulation_slug": "ch1-shallow-foundations-stress",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 1 — Mục 1.3.3.1–1.3.3.2 (PDF tr. 15–18)",
                },
                {
                    "segment_index": 2,
                    "title": "Móng cọc truyền tải trọng sâu & Bài tập lựa chọn móng",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Khi tải trọng công trình rất lớn hoặc tầng mặt là đất yếu dày, móng cọc truyền tải trọng xuống tầng đất tốt sâu bên dưới qua ma sát thành và sức kháng mũi cọc.",
                    "page_number": 20,
                    "highlight_target": {"section": "1.3.3.3", "keywords": ["Móng cọc", "ma sát", "đài cọc"]},
                    "simulation_slug": "ch1-three-phase-soil-foundations",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "questioning",
                    "question_prompt": "Trong điều kiện tải trọng cột tập trung lớn nhưng đất tốt chỉ nằm ở độ sâu 25 m, nên chọn móng bè thông thường hay móng cọc kết hợp đài?",
                    "pause_for_question": True,
                    "source_ref": "Chương 1 — Mục 1.3.3.3–1.3.4 (PDF tr. 19–23)",
                },
            ],
        },

        # --- CHƯƠNG 2 (tr. 26-99) ---
        {
            "slug": "ch2-dam-nen-be-mat-va-sau",
            "chapter_number": 2,
            "title": "Chương 2 (2.1): Đầm nén bề mặt, Đầm nện sâu & Đầm chấn động sâu",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 540,
            "objectives": [
                "Hiểu quan hệ dung trọng khô – độ ẩm tối ưu (Hình 2.1) trong lý luận đầm chặt.",
                "Phân biệt phạm vi chiều sâu xử lý giữa lu tĩnh/rung, đầm nện nặng và đầm chấn động sâu.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Lý luận đầm chặt & Đầm nén bề mặt",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Đầm nén bề mặt dùng xe lu tĩnh, lu rung hoặc lu chân cừu giảm hệ số rỗng của lớp đất mặt tới độ ẩm tối ưu, thích hợp nền đắp mỏng chiều sâu xử lý dưới 1,5 đến 2 mét.",
                    "page_number": 31,
                    "highlight_target": {"section": "2.1.4.1", "keywords": ["Đầm nén bề mặt", "độ chặt", "độ ẩm"]},
                    "simulation_slug": "ch2-surface-compaction",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 2 — Mục 2.1.1–2.1.4.1 (PDF tr. 29–32)",
                },
                {
                    "segment_index": 2,
                    "title": "Đầm nện sâu & Đầm chấn động sâu trên nền cát rời",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Để cải tạo đất đến 6–15 mét, dùng quả đầm nặng thả rơi tự do tạo xung kích hoặc đầu rung chấn động sâu kết hợp dòng nước áp lực giúp hạt cát sắp xếp lại chặt hơn.",
                    "page_number": 34,
                    "highlight_target": {"section": "2.1.4", "keywords": ["đầm nện sâu", "chấn động"]},
                    "simulation_slug": "ch2-dynamic-compaction",
                    "simulation_stage": 3,
                    "camera_preset": "front",
                    "avatar_state": "presenting",
                    "question_prompt": "Khi thi công đầm nện sâu gần nhà dân hiện hữu trong bán kính 15m, rủi ro lớn nhất cần lưu ý là gì?",
                    "pause_for_question": True,
                    "source_ref": "Chương 2 — Hình 2.4–2.7 (PDF tr. 34–37)",
                },
            ],
        },
        {
            "slug": "ch2-the-nen-lop-dem",
            "chapter_number": 2,
            "title": "Chương 2 (2.2): Xử lý nền yếu bằng Lớp đệm Cát/Đá dăm & Vải địa kỹ thuật",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 240,
            "objectives": [
                "Nắm vững nguyên lý phân bố lại ứng suất dưới đáy móng bằng lớp đệm vật liệu rời.",
                "Hiểu trình tự đào thay thế, trải vải địa kỹ thuật và đầm từng lớp kiểm tra K95/K98.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Nguyên lý thay thế nền yếu & Vải địa kỹ thuật",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Phương pháp thế nền đào bỏ một phần lớp đất yếu nông dưới đáy móng (thường dày 1 đến 3 mét) và thay bằng đệm cát thô, cấp phối đá dăm kết hợp vải địa kỹ thuật ngăn lẫn bùn.",
                    "page_number": 42,
                    "highlight_target": {"section": "2.2.5", "keywords": ["vải địa kỹ thuật", "lớp đệm"]},
                    "simulation_slug": "ch2-soil-replacement-cushion",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 2 — Mục 2.2.5, Hình 2.8 (PDF tr. 42)",
                },
                {
                    "segment_index": 2,
                    "title": "Trình tự đào, lót vải & Đầm từng lớp đệm cát",
                    "start_sec": 22.0,
                    "end_sec": 44.0,
                    "narration_text": "Theo Hình 2.10, sau khi hạ mực nước ngầm và đào tới cao trình thiết kế, trải vải địa kỹ thuật phẳng rồi rải từng lớp vật liệu dày 25 đến 30 cm, đầm chặt đạt hệ số K quy định.",
                    "page_number": 47,
                    "highlight_target": {"section": "2.2.7", "keywords": ["trình tự thi công", "thế nền"]},
                    "simulation_slug": "ch2-soil-replacement-cushion",
                    "simulation_stage": 4,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 2 — Mục 2.2.7, Hình 2.10 (PDF tr. 46–47)",
                },
            ],
        },
        {
            "slug": "ch2-bac-tham-va-gia-tai",
            "chapter_number": 2,
            "title": "Chương 2 (2.3): Công nghệ Bấc thấm PVD, Gia tải trước & Cố kết Chân không",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 600,
            "objectives": [
                "Giải thích cơ chế rút ngắn đường thoát nước lỗ rỗng theo phương ngang bằng bấc thấm PVD.",
                "So sánh cơ chế gia tải đất đắp từng đợt với cố kết chân không (phủ màng kín khí).",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Cấu tạo lõi nhựa & Vỏ lọc bấc thấm PVD",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Bấc thấm đứng PVD gồm lõi nhựa dẻo xẻ rãnh bọc vải địa kỹ thuật không dệt, cắm sâu vào tầng sét yếu để rút ngắn đường thoát nước lỗ rỗng từ phương đứng nhiều mét sang phương ngang chỉ bằng nửa khoảng cách bấc.",
                    "page_number": 49,
                    "highlight_target": {"section": "2.3.1", "keywords": ["bấc thấm", "thoát nước"]},
                    "simulation_slug": "ch2-pvd-sand-drainage",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 2 — Mục 2.3.1, Hình 2.12 (PDF tr. 49–51)",
                },
                {
                    "segment_index": 2,
                    "title": "Đắp gia tải trước & Công nghệ Cố kết Chân không",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Kết hợp lớp đệm cát thoát nước ngang và đất đắp gia tải từng đợt hoặc trải 2–3 lớp màng nilon kín khí hút chân không ở áp suất âm 80 kPa giúp cố kết đất yếu mà không sợ trượt trồi mái đắp.",
                    "page_number": 59,
                    "highlight_target": {"section": "2.3.2", "keywords": ["cố kết chân không", "gia tải"]},
                    "simulation_slug": "ch2-pvd-surcharge-embankment",
                    "simulation_stage": 4,
                    "camera_preset": "overview",
                    "avatar_state": "questioning",
                    "question_prompt": "Vì sao khi nền quá yếu dễ mất ổn định mái đắp cao, người ta ưu tiên cố kết chân không thay vì tăng nhanh chiều cao đất gia tải?",
                    "pause_for_question": True,
                    "source_ref": "Chương 2 — Mục 2.3.2, Hình 2.17–2.18 (PDF tr. 58–71)",
                },
            ],
        },
        {
            "slug": "ch2-coc-xi-mang-dat",
            "chapter_number": 2,
            "title": "Chương 2 (2.6): Cọc xi măng đất (Khoan trộn sâu CDM & Jet Grouting)",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 560,
            "objectives": [
                "Phân biệt công nghệ khoan trộn sâu cơ học (CDM/DSM) và phụt vữa áp lực cao (Jet Grouting).",
                "Nắm vững phương pháp khoan lấy lõi, thí nghiệm nén đơn và kiểm tra chất lượng Mục 2.6.4.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Khoan trộn sâu cơ học CDM / DSM",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Khoan trộn sâu dùng cần khoan có cánh cắt quay đều phá vỡ cấu trúc đất yếu và bơm vữa xi măng (phương pháp ướt) hoặc bột xi măng (phương pháp khô) tạo thành trụ đất gia cố.",
                    "page_number": 90,
                    "highlight_target": {"section": "2.6.2", "keywords": ["khoan trộn sâu", "xi măng đất"]},
                    "simulation_slug": "ch2-dsm-deep-soil-mixing",
                    "simulation_stage": 2,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 2 — Mục 2.6.2, Hình 2.30 (PDF tr. 89–92)",
                },
                {
                    "segment_index": 2,
                    "title": "Phụt vữa áp lực cao Jet Grouting & Kiểm tra chất lượng",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Jet Grouting dùng tia vữa xi măng áp lực rất cao 20–45 MPa cắt xói và trộn đất theo 1, 2 hoặc 3 pha (nước, khí, vữa). Sau 28 ngày tiến hành khoan lấy lõi mẫu xác định cường độ nén một trục qu.",
                    "page_number": 94,
                    "highlight_target": {"section": "2.6.3", "keywords": ["phụt vữa áp lực cao", "kiểm tra"]},
                    "simulation_slug": "ch2-jet-grouting",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 2 — Mục 2.6.3–2.6.4 (PDF tr. 92–97)",
                },
            ],
        },

        # --- CHƯƠNG 3 (tr. 100-148) ---
        {
            "slug": "ch3-khoan-phut-nen-da",
            "chapter_number": 3,
            "title": "Chương 3 (3.2): Khoan phụt vữa Màn chống thấm trong Nền đá nứt nẻ",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 540,
            "objectives": [
                "Phân biệt trình tự phụt từ trên xuống và phụt từ dưới lên trong đá nứt nẻ.",
                "Hiểu sơ đồ phụt vữa một chiều và phụt tuần hoàn (Mục 3.2.3 & 3.2.6).",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Màn chống thấm dưới đập & Quy trình ép nước Lu-giông",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Khoan phụt xi măng trong nền đá nứt nẻ nhằm lấp đầy khe nứt bằng vữa xi măng, tạo màn chống thấm giảm lưu lượng thấm và áp lực đẩy ngược dưới công trình thủy lợi. Trước phụt phải thí nghiệm ép nước xác định độ thấm đơn vị q.",
                    "page_number": 107,
                    "highlight_target": {"section": "3.2.3", "keywords": ["khoan phụt", "nền đá"]},
                    "simulation_slug": "ch3-rock-grouting-curtain",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 3 — Mục 3.2.1–3.2.3 (PDF tr. 101–110)",
                },
                {
                    "segment_index": 2,
                    "title": "Phụt phân đoạn từ trên xuống vs từ dưới lên & Phụt tuần hoàn",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Khi đá nứt nẻ mạnh phía trên, áp dụng phụt phân đoạn từ trên xuống để khoan tiếp phân đoạn dưới an toàn. Hệ thống phụt tuần hoàn giữ vữa chuyển động liên tục, tránh lắng đọng tắc ống khi lưu lượng hấp thụ nhỏ.",
                    "page_number": 116,
                    "highlight_target": {"section": "3.2.6", "keywords": ["Trình tự khoan phụt", "tuần hoàn"]},
                    "simulation_slug": "ch3-grouting-topdown-circulating",
                    "simulation_stage": 3,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 3 — Mục 3.2.6 (PDF tr. 116–126)",
                },
            ],
        },
        {
            "slug": "ch3-khoan-phut-man-chong-tham",
            "chapter_number": 3,
            "title": "Chương 3 (3.3): Khoan phụt Nền cát sỏi Ống Măng séc, Tampon kép & Sự cố",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 620,
            "objectives": [
                "Hiểu cấu tạo ống măng séc đục lỗ bọc màng cao su một chiều và bộ tampon kép.",
                "Phân tích nguyên nhân và xử lý các sự cố khoan phụt thường gặp theo Bảng 3.7.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Cấu trúc lỗ khoan Ống Măng séc, Vữa áo & Tampon kép",
                    "start_sec": 0.0,
                    "end_sec": 25.0,
                    "narration_text": "Trong nền cát sỏi rời rạc dễ sập thành, lỗ khoan được bọc vữa áo sét–xi măng rồi đặt ống măng séc có lỗ ngang bọc vòng cao su. Bộ tampon kép bơm nở cao su cô lập từng phân đoạn phụt vữa đa pha có kiểm soát.",
                    "page_number": 133,
                    "highlight_target": {"section": "3.3.3", "keywords": ["Cấu trúc lỗ khoan", "ống", "măng séc"]},
                    "simulation_slug": "ch3-sleeve-pipe-sand-gravel",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 3 — Mục 3.3.3–3.3.8 (PDF tr. 133–141)",
                },
                {
                    "segment_index": 2,
                    "title": "Phân tích sự cố Khoan phụt & Kiểm tra chất lượng Bảng 3.7",
                    "start_sec": 25.0,
                    "end_sec": 48.0,
                    "narration_text": "Khi thi công phụt vữa có thể gặp hiện tượng vữa trào lên mặt đất, mất áp đột ngột hoặc thông sang hố lân cận. Cần hạ áp lực, làm đặc nồng độ vữa hoặc bơm tạm gián đoạn để đóng nút đường thấm.",
                    "page_number": 142,
                    "highlight_target": {"section": "3.3.9", "keywords": ["sự cố", "xử lý"]},
                    "simulation_slug": "ch3-grouting-incidents-table37",
                    "simulation_stage": 3,
                    "camera_preset": "overview",
                    "avatar_state": "questioning",
                    "question_prompt": "Nếu vữa xi măng trào ngược theo khe hở dọc thân ống lên mặt hố khoan khi đang bơm, bước xử lý ưu tiên theo Mục 3.3.9 là gì?",
                    "pause_for_question": True,
                    "source_ref": "Chương 3 — Mục 3.3.9 & Bảng 3.7 (PDF tr. 142–143)",
                },
            ],
        },
        {
            "slug": "ch3-tuong-hao-bentonite",
            "chapter_number": 3,
            "title": "Chương 3 (3.4): Chống thấm bằng Tường hào Bentonite",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 210,
            "objectives": [
                "Hiểu vai trò giữ thành hào chống sập của dung dịch sét Bentonite khi đào.",
                "Nắm vững quy trình 7 bước đào hào, vệ sinh, trộn và lấp hào Bentonite–xi măng–đất.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Đào hào & Giữ thành bằng dung dịch Bentonite",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Tường hào Bentonite là hào hẹp liên tục đào ngập trong dung dịch Bentonite tỷ trọng 1,04–1,15 g/cm³ tạo lớp màng sét mỏng bịt lỗ rỗng vách hào ngăn nước ngầm tràn vào.",
                    "page_number": 144,
                    "highlight_target": {"section": "3.4.1", "keywords": ["Tường hào Bentonite", "Đào hào"]},
                    "simulation_slug": "ch3-bentonite-slurry-trench",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 3 — Mục 3.4.1–3.4.3 (PDF tr. 144–145)",
                },
                {
                    "segment_index": 2,
                    "title": "Lấp hào vật liệu chống thấm & Kiểm tra chất lượng",
                    "start_sec": 22.0,
                    "end_sec": 42.0,
                    "narration_text": "Sau vệ sinh đáy hào, vật liệu hỗn hợp đất–bentonite hoặc xi măng–bentonite được lấp ngược từ đáy lên bằng ống Tremie đẩy dung dịch cũ lên, đạt hệ số thấm sau đóng rắn nhỏ hơn 10 mũ trừ 6 cm/s.",
                    "page_number": 146,
                    "highlight_target": {"section": "3.4.7", "keywords": ["Kiểm tra chất lượng", "Lấp hào"]},
                    "simulation_slug": "ch3-bentonite-slurry-trench",
                    "simulation_stage": 4,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 3 — Mục 3.4.5–3.4.7 (PDF tr. 146–147)",
                },
            ],
        },

        # --- CHƯƠNG 4 (tr. 149-215) ---
        {
            "slug": "ch4-coc-btct-duc-san",
            "chapter_number": 4,
            "title": "Chương 4 (4.1): Thi công Cọc BTCT đúc sẵn — Đóng, Ép tĩnh & Rung",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 540,
            "objectives": [
                "Hiểu nguyên tắc móc cẩu 2 điểm tại 0,21L để cân bằng mô men uốn khi cẩu cọc.",
                "So sánh phạm vi áp dụng, ưu nhược điểm của búa đóng, máy ép tĩnh thủy lực và búa rung.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Chế tạo, Vận chuyển & Cẩu lắp cọc BTCT đúc sẵn",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Khi cẩu cọc BTCT đúc sẵn từ bãi đúc hoặc dựng cọc vào giá búa, phải treo đúng vị trí móc cẩu tính toán như 0,207L từ hai đầu cọc nhằm tránh nứt gãy cọc do mô men âm dương vượt cường độ bê tông.",
                    "page_number": 153,
                    "highlight_target": {"section": "4.1.2", "keywords": ["Chế tạo", "cẩu lắp cọc"]},
                    "simulation_slug": "ch4-precast-lifting-splicing",
                    "simulation_stage": 2,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 4 — Mục 4.1.2 (PDF tr. 153–154)",
                },
                {
                    "segment_index": 2,
                    "title": "Hạ cọc bằng Búa đóng Diesel / Thủy lực & Ép tĩnh đối trọng",
                    "start_sec": 22.0,
                    "end_sec": 46.0,
                    "narration_text": "Trong công trường thoáng dùng búa đóng cọc dựa vào độ chối cuối cùng theo nhát đập; tại đô thị nhạy cảm tiếng ồn và rung chấn dùng máy ép cọc tĩnh thủy lực kiểm soát đồng thời lực ép P và hành trình lún.",
                    "page_number": 168,
                    "highlight_target": {"section": "4.1.4", "keywords": ["ép", "đóng", "cọc"]},
                    "simulation_slug": "ch4-static-pile-pressing",
                    "simulation_stage": 3,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "question_prompt": "Vì sao khi thi công sát công trình dân dụng lâu năm trong đô thị, máy ép tĩnh cọc thường được ưu tiên hơn búa đóng Diesel?",
                    "pause_for_question": True,
                    "source_ref": "Chương 4 — Mục 4.1.3–4.1.5 (PDF tr. 155–182)",
                },
            ],
        },
        {
            "slug": "ch4-coc-khoan-nhoi-v3",
            "chapter_number": 4,
            "title": "Chương 4 (4.2 Flagship): Thi công & Kiểm tra chất lượng Cọc khoan nhồi BTCT",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 780,
            "objectives": [
                "Làm chủ đầy đủ trình tự thi công cọc khoan nhồi từ định vị ống vách đến nghiệm thu CSL/PIT.",
                "Giải thích được cơ chế dung dịch Bentonite và nguyên tắc đổ bê tông ngập ống Tremie tối thiểu 2m.",
            ],
            "segments": _flagship_ch4_segments(),
        },
        {
            "slug": "ch4-coc-khoan-nhoi-quick",
            "chapter_number": 4,
            "title": "Chương 4 (Học nhanh 3–5 phút): Trọng tâm Quy trình Cọc khoan nhồi",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 210,
            "objectives": ["Tóm tắt 3 khâu trọng tâm giữ thành, vệ sinh hố và hạ lồng cốt thép cọc nhồi."],
            "segments": _flagship_ch4_segments()[:3],
        },

        # --- CHƯƠNG 5 (tr. 216-273) ---
        {
            "slug": "ch5-bao-ve-ho-mong-do-thi",
            "chapter_number": 5,
            "title": "Chương 5 (5.1–5.2): Đào hố móng, Chống đỡ & Bảo vệ công trình lân cận",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 540,
            "objectives": [
                "Phân biệt giải pháp đào mái dốc tự nhiên (khu vực rộng) và tường chắn thẳng đứng (đô thị).",
                "Hiểu ảnh hưởng của hạ mực nước ngầm tới lún mặt đất công trình lân cận.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Đào hố móng mở mái dốc vs Tường chắn thẳng đứng",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Trong mặt bằng rộng và hố đào nông, có thể đào mở mái dốc tự nhiên hoặc giật cấp kết hợp rãnh thu nước chân mái. Khi mặt bằng đô thị chật hẹp sát nhà dân, bắt buộc dùng kết cấu chắn giữ thẳng đứng.",
                    "page_number": 220,
                    "highlight_target": {"section": "5.2.1", "keywords": ["chống đỡ hố móng", "chắn giữ"]},
                    "simulation_slug": "ch5-open-cut-slope-dewatering",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 5 — Mục 5.1–5.2.2 (PDF tr. 216–224)",
                },
                {
                    "segment_index": 2,
                    "title": "Hệ giằng chống ngang & Biện pháp Top-Down trong đô thị",
                    "start_sec": 22.0,
                    "end_sec": 44.0,
                    "narration_text": "Để hạn chế chuyển vị đỉnh tường chắn, lắp hệ thanh chống thép chữ H (Strut) hoặc sàn hầm theo công nghệ Top-Down ngay sau từng đợt đào, đồng thời quan trắc chặt công trình kế bên.",
                    "page_number": 233,
                    "highlight_target": {"section": "5.2.3", "keywords": ["giằng chống", "neo giữ"]},
                    "simulation_slug": "ch5-deep-excavation-urban",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 5 — Mục 5.2.3–5.2.4 (PDF tr. 228–235)",
                },
            ],
        },
        {
            "slug": "ch5-cu-thep-cu-bt-dul",
            "chapter_number": 5,
            "title": "Chương 5 (5.3–5.4): Thi công Cừ thép Larsen & Cừ ván BTCT Dự ứng lực",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 240,
            "objectives": [
                "Hiểu trình tự hạ cừ Larsen bằng khung dẫn hướng và biện pháp chống xói nước cừ ván BT DƯL.",
                "Nhận diện sự cố nghiêng vặn khóa cừ, rò thấm khe cừ và cách khắc phục.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Thi công hạ cừ thép Larsen bằng búa rung & khung dẫn",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Cừ thép Larsen dạng chữ U hoặc Z được ngàm khóa liên tiếp bằng búa rung thủy lực dọc theo hệ khung vây dẫn hướng hai tầng nhằm đảm bảo độ thẳng đứng và độ kín nước dọc khóa cừ.",
                    "page_number": 241,
                    "highlight_target": {"section": "5.3.3", "keywords": ["hạ cừ", "cừ thép"]},
                    "simulation_slug": "ch5-larsen-sheet-pile-strut",
                    "simulation_stage": 2,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 5 — Mục 5.3.1–5.3.5 (PDF tr. 240–245)",
                },
                {
                    "segment_index": 2,
                    "title": "Hạ cừ Bê tông Dự ứng lực SW/SP & Xử lý thấm khe nối",
                    "start_sec": 22.0,
                    "end_sec": 44.0,
                    "narration_text": "Cừ ván bê tông dự ứng lực tiết diện lớn chịu mô men cao, có thể kết hợp xói nước áp lực cao qua mũi cừ để xuyên tầng cát chặt rồi bơm vữa bịt khe hở mộng âm dương.",
                    "page_number": 247,
                    "highlight_target": {"section": "5.4.2", "keywords": ["cừ", "dự ứng lực"]},
                    "simulation_slug": "ch5-prestressed-concrete-sheet-pile",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 5 — Mục 5.4 (PDF tr. 246–250)",
                },
            ],
        },
        {
            "slug": "ch5-tuong-barrette-neo-bit-day",
            "chapter_number": 5,
            "title": "Chương 5 (5.5–5.7 Deep Dive): Tường Barrette, Neo đất, Bịt đáy & Tình huống",
            "lesson_mode": "deep_dive",
            "estimated_duration_sec": 840,
            "objectives": [
                "Nắm vững quy trình đào từng tấm panel Barrette dùng gầu ngoạm thủy lực, khớp nối Waterstop và ống Tremie.",
                "Phân tích bài toán Neo đất dự ứng lực, Bê tông bịt đáy chống đẩy bục và tình huống hố sâu cuối Chương 5.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Thi công Tường trong đất (Tường Barrette / Diaphragm Wall)",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Tường Barrette thi công theo các tấm panel liên tiếp có tường dẫn giữ thành bằng dung dịch Bentonite, sử dụng gầu ngoạm thủy lực, đặt gioăng cản nước tại khớp nối tấm rồi hạ lồng thép và đổ bê tông bằng hai ống Tremie.",
                    "page_number": 251,
                    "highlight_target": {"section": "5.5.2", "keywords": ["tường Barrette", "tấm tường", "Bentonite"]},
                    "simulation_slug": "ch5-barrette-diaphragm-wall",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 5 — Mục 5.5 (PDF tr. 250–259)",
                },
                {
                    "segment_index": 2,
                    "title": "Thi công Neo đất, Bịt đáy & Phân tích Tình huống cuối Chương 5",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Khi không thể đặt thanh chống trong lòng hố rộng, dùng neo đất kéo căng truyền lực vào tầng đất tốt ngoài vùng trượt. Trường hợp mực nước ngầm có áp dưới đáy hố, phải đổ lớp bê tông bịt đáy dưới nước trước khi bơm khô. Nhớ rằng không được kết luận một phương án là an toàn nếu thiếu số liệu khảo sát địa kỹ thuật và tính toán ổn định chi tiết.",
                    "page_number": 265,
                    "highlight_target": {"section": "5.7.1", "keywords": ["Bịt đáy", "neo đất", "ổn định"]},
                    "simulation_slug": "ch5-bottom-sealing-plug",
                    "simulation_stage": 3,
                    "camera_preset": "overview",
                    "avatar_state": "questioning",
                    "question_prompt": "Đối với tình huống hố móng sâu 5m trong đô thị cuối Chương 5 (tr. 272), ngoài việc chọn loại tường chắn, ta phải yêu cầu bổ sung những số liệu khảo sát và tính kiểm tra kỹ thuật nào?",
                    "pause_for_question": True,
                    "source_ref": "Chương 5 — Mục 5.6–5.7 & Tình huống (PDF tr. 259–273)",
                },
            ],
        },

        # --- CHƯƠNG 6 (tr. 274-296) ---
        {
            "slug": "ch6-bim-iot-digital-twin",
            "chapter_number": 6,
            "title": "Chương 6 (6.2 & 6.4–6.6): BIM 4D, IoT Quan trắc, DMS–GIS & Digital Twin",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 240,
            "objectives": [
                "Liên kết mô hình BIM 4D tiến độ thi công với hệ thống quan trắc lún, nghiêng và áp lực nước.",
                "Hiểu luồng dữ liệu DMS – BIM – IoT – GIS hướng tới Bản sao số (Digital Twin).",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Mô hình BIM 3D / 4D & Phát hiện xung đột thi công",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "BIM 4D tích hợp trực tiếp trục thời gian tiến độ lên mô hình không gian 3D nền móng, hỗ trợ phát hiện sớm xung đột giữa đài cọc, tường vây, hệ giằng chống và hạ tầng kỹ thuật ngầm trước khi thi công ngoài công trường.",
                    "page_number": 278,
                    "highlight_target": {"section": "6.2.2", "keywords": ["4D", "BIM", "xung đột"]},
                    "simulation_slug": "ch6-bim4d-iot-digital-twin",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 6 — Mục 6.2 (PDF tr. 277–279)",
                },
                {
                    "segment_index": 2,
                    "title": "Dashboard IoT Quan trắc & Hệ sinh thái Digital Twin DMS–GIS",
                    "start_sec": 24.0,
                    "end_sec": 44.0,
                    "narration_text": "Các cảm biến Inclinometer đo nghiêng tường vây, Piezometer đo áp lực nước lỗ rỗng và mốc đo lún kết nối trực tuyến với hệ thống DMS lưu trữ hồ sơ pháp lý và GIS, hình thành Bản sao số công trường (Digital Twin). Mọi biểu đồ giảng dạy trong phần mềm luôn được ghi nhãn rõ là dữ liệu mô phỏng học tập.",
                    "page_number": 284,
                    "highlight_target": {"section": "6.4.2", "keywords": ["IoT", "giám sát", "Digital Twin"]},
                    "simulation_slug": "ch6-iot-dms-gis-monitoring",
                    "simulation_stage": 3,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 6 — Mục 6.4–6.6 (PDF tr. 283–292)",
                },
            ],
        },
        {
            "slug": "ch6-plaxis-phan-tich-giai-doan",
            "chapter_number": 6,
            "title": "Chương 6 (6.3): Phân tích Giai đoạn Thi công Nền móng bằng PLAXIS FEM",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 210,
            "objectives": [
                "Hiểu trình tự phân tích phần tử hữu hạn theo giai đoạn thi công (Staged Construction).",
                "Phân biệt minh họa giáo dục định tính với mô hình FEM PLAXIS có thông số đất kiểm định.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Mô hình phần tử hữu hạn theo từng bước đào – chống",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Phân tích PLAXIS 2D/3D chia quá trình thi công hố móng hoặc xử lý nền thành từng pha Staged Construction để dự báo chính xác chuyển vị ngang tường chắn, lún bề mặt và nội lực thanh chống theo thời gian.",
                    "page_number": 280,
                    "highlight_target": {"section": "6.3.2", "keywords": ["Plaxis", "giai đoạn thi công"]},
                    "simulation_slug": "ch6-plaxis-staged-analysis",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 6 — Mục 6.3.1–6.3.3 (PDF tr. 279–282)",
                },
                {
                    "segment_index": 2,
                    "title": "Đối chiếu số liệu quan trắc & Hiệu chỉnh mô hình thực tế",
                    "start_sec": 22.0,
                    "end_sec": 44.0,
                    "narration_text": "Trong thiết kế thực tế, kết quả tính toán từ PLAXIS phải được hiệu chỉnh (Back Analysis) theo dữ liệu quan trắc công trường và hồ sơ địa chất kiểm định chứ không sử dụng số liệu minh họa giáo dục để phê duyệt an toàn công trình.",
                    "page_number": 283,
                    "highlight_target": {"section": "6.3.6", "keywords": ["thực tiễn", "Plaxis"]},
                    "simulation_slug": "ch6-plaxis-staged-analysis",
                    "simulation_stage": 4,
                    "camera_preset": "overview",
                    "avatar_state": "questioning",
                    "question_prompt": "Vì sao không thể dùng đồ thị minh họa giáo dục để thay thế kết quả tính toán PLAXIS khi thẩm tra an toàn hố móng thực tế?",
                    "pause_for_question": True,
                    "source_ref": "Chương 6 — Mục 6.3.5–6.3.6 (PDF tr. 282–283)",
                },
            ],
        },
    ]


def _sync_lesson_segments_and_events(
    db: Session,
    lv: LessonVersion,
    bp: dict[str, Any],
    figures_by_page: dict[int, Figure],
) -> tuple[list[dict[str, Any]], float]:
    events_for_manifest: list[dict[str, Any]] = []
    for seg_d in bp["segments"]:
        seg = LessonSegment(
            lesson_version_id=lv.id,
            segment_index=seg_d["segment_index"],
            title=seg_d["title"],
            start_sec=seg_d["start_sec"],
            end_sec=seg_d["end_sec"],
            narration_text=seg_d["narration_text"],
            page_number=seg_d.get("page_number"),
            highlight_target_json=seg_d.get("highlight_target", {}),
            simulation_slug=seg_d.get("simulation_slug"),
            simulation_stage=seg_d.get("simulation_stage"),
            camera_preset=seg_d.get("camera_preset"),
            avatar_state=seg_d.get("avatar_state", "explaining"),
            question_prompt=seg_d.get("question_prompt"),
            pause_for_question=bool(seg_d.get("pause_for_question", False)),
            source_ref=seg_d.get("source_ref"),
        )
        db.add(seg)
        db.flush()

        ts = float(seg.start_sec)
        if seg.page_number:
            ev = LessonTimelineEvent(
                lesson_version_id=lv.id,
                segment_id=seg.id,
                timestamp_sec=ts,
                event_type="OPEN_BOOK_PAGE",
                payload_json={"pdf_page_index": seg.page_number},
            )
            db.add(ev)
            events_for_manifest.append({"timestamp_sec": ts, "event_type": "OPEN_BOOK_PAGE", "payload": ev.payload_json})

            ht = seg_d.get("highlight_target") or {}
            if ht:
                ev_hl = LessonTimelineEvent(
                    lesson_version_id=lv.id,
                    segment_id=seg.id,
                    timestamp_sec=ts + 0.15,
                    event_type="HIGHLIGHT_TEXT",
                    payload_json={"pdf_page_index": seg.page_number, **ht},
                )
                db.add(ev_hl)
                events_for_manifest.append({"timestamp_sec": ts + 0.15, "event_type": "HIGHLIGHT_TEXT", "payload": ev_hl.payload_json})

            fig = figures_by_page.get(seg.page_number)
            if fig:
                ev_fig = LessonTimelineEvent(
                    lesson_version_id=lv.id,
                    segment_id=seg.id,
                    timestamp_sec=ts + 0.5,
                    event_type="SHOW_IMAGE",
                    payload_json={"figure_code": fig.figure_code, "caption": fig.caption, "pdf_page_index": fig.pdf_page_index},
                )
                db.add(ev_fig)
                events_for_manifest.append({"timestamp_sec": ts + 0.5, "event_type": "SHOW_IMAGE", "payload": ev_fig.payload_json})

        if seg.simulation_slug:
            ev_sim = LessonTimelineEvent(
                lesson_version_id=lv.id,
                segment_id=seg.id,
                timestamp_sec=ts + 0.3,
                event_type="SET_SIMULATION_STAGE",
                payload_json={"simulation_slug": seg.simulation_slug, "stage_index": seg.simulation_stage or 1, "camera_preset": seg.camera_preset or "overview"},
            )
            db.add(ev_sim)
            events_for_manifest.append({"timestamp_sec": ts + 0.3, "event_type": "SET_SIMULATION_STAGE", "payload": ev_sim.payload_json})

        if seg.pause_for_question and seg.question_prompt:
            q_ts = max(ts, float(seg.end_sec) - 3.5)
            ev_q = LessonTimelineEvent(
                lesson_version_id=lv.id,
                segment_id=seg.id,
                timestamp_sec=q_ts,
                event_type="ASK_QUESTION",
                payload_json={"question_prompt": seg.question_prompt, "pause_for_question": True},
            )
            db.add(ev_q)
            events_for_manifest.append({"timestamp_sec": q_ts, "event_type": "ASK_QUESTION", "payload": ev_q.payload_json})

    dur = float(bp["segments"][-1]["end_sec"]) if bp["segments"] else 60.0
    return events_for_manifest, dur


def ensure_default_lessons_and_manifests(db: Session) -> dict[str, int]:
    """Idempotently seed all 18 curated SmartLessons (Chapters 1-6) + SimulationManifests for all simulations."""
    book = db.query(Book).filter(Book.slug == "cong-nghe-xu-ly-nen-mong").first()
    if not book:
        book = db.query(Book).first()
    if not book:
        return {"lessons_created": 0, "manifests_created": 0}

    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    chapters = {c.chapter_number: c for c in db.query(Chapter).filter(Chapter.book_version_id == ver.id).all()} if ver else {}
    figures_by_page: dict[int, Figure] = {}
    if ver:
        for fig in db.query(Figure).filter(Figure.book_version_id == ver.id).all():
            figures_by_page.setdefault(fig.pdf_page_index, fig)

    lessons_created = 0
    for bp in _chapter_seed_blueprints():
        existing = db.query(SmartLesson).filter(SmartLesson.slug == bp["slug"]).first()
        ch = chapters.get(bp["chapter_number"])
        if existing:
            lv = (
                db.query(LessonVersion)
                .filter(LessonVersion.lesson_id == existing.id)
                .order_by(LessonVersion.version_number.desc())
                .first()
            )
            # Upgrade unedited V3.0 baseline seeds to accurate V3.1 page mappings & SHOW_IMAGE/HIGHLIGHT_TEXT events
            if lv and lv.changelog == "Khởi tạo bài giảng V3.0 theo giáo trình gốc":
                existing.title = bp["title"]
                existing.lesson_mode = bp["lesson_mode"]
                existing.learning_objectives_json = bp["objectives"]
                existing.estimated_duration_sec = bp["estimated_duration_sec"]
                db.query(LessonTimelineEvent).filter(LessonTimelineEvent.lesson_version_id == lv.id).delete()
                db.query(LessonSegment).filter(LessonSegment.lesson_version_id == lv.id).delete()
                lv.changelog = V31_SEED_CHANGELOG
                events_for_manifest, dur = _sync_lesson_segments_and_events(db, lv, bp, figures_by_page)
                build_and_store_sync_manifest(
                    db, target_type="smart_lesson", target_id=existing.id, audio_url=None, video_url=None, vtt_url=None,
                    duration_sec=dur, events=events_for_manifest,
                )
            continue

        lesson = SmartLesson(
            book_id=book.id,
            book_version_id=ver.id if ver else None,
            chapter_id=ch.id if ch else None,
            slug=bp["slug"],
            title=bp["title"],
            lesson_mode=bp["lesson_mode"],
            learning_objectives_json=bp["objectives"],
            estimated_duration_sec=bp["estimated_duration_sec"],
            review_status="published",
            expert_verified=True,
        )
        db.add(lesson)
        db.flush()

        lv = LessonVersion(
            lesson_id=lesson.id,
            version_number=1,
            changelog=V31_SEED_CHANGELOG,
            is_published=True,
        )
        db.add(lv)
        db.flush()

        events_for_manifest, dur = _sync_lesson_segments_and_events(db, lv, bp, figures_by_page)
        build_and_store_sync_manifest(
            db,
            target_type="smart_lesson",
            target_id=lesson.id,
            audio_url=None,
            video_url=None,
            vtt_url=None,
            duration_sec=dur,
            events=events_for_manifest,
        )
        lessons_created += 1

    # Seed SimulationManifest + AnimationClip metadata across all Simulation rows
    manifests_created = 0
    for sim in db.query(Simulation).all():
        sm = db.query(SimulationManifest).filter(SimulationManifest.simulation_id == sim.id).first()
        is_ch4_hero = sim.slug == "ch4-bored-pile-construction"
        if not sm:
            sm = SimulationManifest(
                simulation_id=sim.id,
                model_url=sim.glb_url,
                video_url=sim.video_url,
                subtitle_vtt_url=sim.captions_vtt_url,
                quality_tier="high_quality" if is_ch4_hero else "preview",
                camera_presets_json=[
                    {"id": "overview", "label": "Tổng thể"},
                    {"id": "front", "label": "Chính diện"},
                    {"id": "section", "label": "Mặt cắt địa chất"},
                    {"id": "plan", "label": "Mặt bằng"},
                ],
                section_planes_json={"x": 8.0, "y": 8.0, "z": 8.0},
                labels_json=[],
                timeline_json=sim.steps_json or [],
                review_status="published" if is_ch4_hero else "pending_review",
                audit_notes=(
                    "Đã nâng cấp Full HD 1920x1080 @ 24fps PBR + Thuyết minh + Video Avatar PiP V3.0."
                    if is_ch4_hero
                    else "Video Quick Preview 960x540 có thoại Piper — xếp hàng nâng cấp Full HD theo lộ trình V3.1."
                ),
            )
            db.add(sm)
            db.flush()
            for idx_st, st in enumerate(sim.steps_json or [], start=1):
                db.add(
                    AnimationClip(
                        simulation_manifest_id=sm.id,
                        clip_name=st.get("title") or f"Bước {idx_st}",
                        stage_index=int(st.get("step_index") or idx_st),
                        start_sec=float((idx_st - 1) * 1.5),
                        end_sec=float(idx_st * 1.5),
                        camera_preset="overview" if idx_st % 2 == 1 else "section",
                        description=st.get("purpose"),
                    )
                )
            manifests_created += 1
    db.commit()
    return {"lessons_created": lessons_created, "manifests_created": manifests_created}
