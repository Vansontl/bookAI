"""Smart Classroom Engine V3.0 — Unified LessonScript, Synchronized Event Timeline & Simulation Manifests."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.config import ROOT_DIR
from services.api.app.models import (
    AnimationClip,
    Book,
    BookVersion,
    Chapter,
    LessonSegment,
    LessonTimelineEvent,
    LessonVersion,
    Section,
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


def _flagship_ch4_segments() -> list[dict[str, Any]]:
    """Canonical Ch.4 Mục 4.2 Cọc khoan nhồi 9-stage interactive LessonScript."""
    return [
        {
            "segment_index": 1,
            "title": "Tổng quan & Định vị tim cọc — Hạ ống vách",
            "start_sec": 0.0,
            "end_sec": 14.0,
            "narration_text": "Chào mừng các bạn đến với bài giảng thông minh Chương 4 Mục 4.2: Công nghệ thi công cọc khoan nhồi BTCT. Đầu tiên là công tác định vị tim cọc bằng máy toàn đạc và hạ ống vách dẫn hướng cao hơn mặt đất 15 cm để giữ ổn định miệng hố khoan.",
            "page_number": 184,
            "highlight_target": {"section": "4.2.4", "keywords": ["ống vách", "định vị tim cọc"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 1,
            "camera_preset": "overview",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.4 (PDF tr. 184)",
        },
        {
            "segment_index": 2,
            "title": "Khoan tạo lỗ & Dung dịch Bentonite giữ thành",
            "start_sec": 14.0,
            "end_sec": 29.0,
            "narration_text": "Giai đoạn 2: Máy khoan xoay cần Kelly hạ gầu xoắn khoan qua các lớp đất yếu đến tầng chịu lực ở độ sâu thiết kế. Dung dịch Bentonite duy trì cột áp thủy tĩnh cao hơn mực nước ngầm để chống sập vách hố khoan.",
            "page_number": 188,
            "highlight_target": {"section": "4.2.5", "keywords": ["Bentonite", "cần Kelly"]},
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
            "highlight_target": {"section": "4.2.5.3", "keywords": ["thổi rửa", "mùn lắng"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 3,
            "camera_preset": "section",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.5.3 (PDF tr. 192)",
        },
        {
            "segment_index": 4,
            "title": "Hạ lồng cốt thép D1000 & Kiểm tra tương tác",
            "start_sec": 43.0,
            "end_sec": 59.0,
            "narration_text": "Giai đoạn 4: Cần trục bánh xích cẩu lắp lồng cốt thép có gắn các bánh con kê bê tông định tâm và 3 ống siêu âm. Theo bạn, vai trò chính của con kê bê tông dọc lồng thép là gì?",
            "page_number": 195,
            "highlight_target": {"section": "4.2.6", "keywords": ["lồng cốt thép", "con kê", "ống siêu âm"]},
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
            "highlight_target": {"section": "4.2.7", "keywords": ["Tremie", "2 mét", "nút cách ly"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 4,
            "camera_preset": "front",
            "avatar_state": "presenting",
            "source_ref": "Chương 4 — Mục 4.2.7 (PDF tr. 199)",
        },
        {
            "segment_index": 6,
            "title": "Hoàn thiện đầu cọc & Kiểm tra chất lượng (Siêu âm CSL / PIT)",
            "start_sec": 77.0,
            "end_sec": 95.0,
            "narration_text": "Cuối cùng, rút ống vách bảo vệ và nghiệm thu chất lượng thân cọc bằng phương pháp siêu âm xuyên cọc qua các ống đặt sẵn và thí nghiệm biến dạng nhỏ PIT để phát hiện kịp thời các khuyết tật thắt cổ cọc hoặc rỗ tổ ong.",
            "page_number": 206,
            "highlight_target": {"section": "4.2.8", "keywords": ["siêu âm", "PIT", "khuyết tật"]},
            "simulation_slug": "ch4-bored-pile-construction",
            "simulation_stage": 5,
            "camera_preset": "overview",
            "avatar_state": "explaining",
            "source_ref": "Chương 4 — Mục 4.2.8 (PDF tr. 206)",
        },
    ]


def _chapter_seed_blueprints() -> list[dict[str, Any]]:
    """Curated core SmartLessons scaling across all 6 Chapters anchored strictly to textbook pages."""
    return [
        {
            "slug": "ch1-cau-tao-dat-va-chon-mong",
            "chapter_number": 1,
            "title": "Chương 1: Cấu tạo 3 pha của đất & Nguyên tắc lựa chọn loại móng",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 210,
            "objectives": [
                "Hiểu rõ mối quan hệ thể 3 pha (hạt rắn, nước, khí) và ảnh hưởng của độ rỗng, độ ẩm.",
                "Phân biệt nền đất yếu và nền thấm trong điều kiện thủy văn công trình.",
                "Nắm vững phạm vi áp dụng của móng nông (đơn, băng, bè) và móng sâu (cọc).",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Mô hình cấu tạo ba pha của đất",
                    "start_sec": 0.0,
                    "end_sec": 22.0,
                    "narration_text": "Mỗi phân tố đất tự nhiên gồm 3 pha: hạt khoáng vật rắn, nước trong lỗ rỗng và không khí. Tỷ lệ giữa các pha quy định tính nén lún và tính thấm của nền công trình.",
                    "page_number": 8,
                    "simulation_slug": "ch1-three-phase-soil-foundations",
                    "simulation_stage": 1,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 1 — Mục 1.1 (PDF tr. 8)",
                },
                {
                    "segment_index": 2,
                    "title": "Phân biệt nền đất yếu & nền thấm",
                    "start_sec": 22.0,
                    "end_sec": 42.0,
                    "narration_text": "Nền đất yếu có hệ số rỗng lớn, mô đun biến dạng nhỏ và cường độ kháng cắt thấp. Ngược lại, nền cát sỏi hoặc đá nứt nẻ có hệ số thấm lớn gây mất nước và áp lực đẩy ngược.",
                    "page_number": 15,
                    "simulation_slug": "ch1-weak-vs-permeable-soil",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "presenting",
                    "question_prompt": "Khi gặp lớp bùn sét dày 12m bão hòa nước, cần xử lý lún hay xử lý chống thấm là chính?",
                    "pause_for_question": True,
                    "source_ref": "Chương 1 — Mục 1.2 (PDF tr. 15)",
                },
            ],
        },
        {
            "slug": "ch2-bac-tham-va-gia-tai",
            "chapter_number": 2,
            "title": "Chương 2: Công nghệ Bấc thấm PVD kết hợp Gia tải trước xử lý nền yếu",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 600,
            "objectives": [
                "Giải thích cơ chế rút ngắn đường thoát nước lỗ rỗng theo phương ngang bằng bấc thấm PVD.",
                "Phân tích ảnh hưởng của bước lưới bấc thấm (tam giác / vuông) tới thời gian cố kết.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Nguyên lý thoát nước xuyên tâm PVD",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Bấc thấm đứng PVD tạo mạng lưới kênh dẫn thẳng đứng trong tầng bùn sét thấm kém, rút ngắn chiều dài đường thoát nước từ vài mét đứng xuống còn một nửa khoảng cách bấc nằm ngang.",
                    "page_number": 62,
                    "simulation_slug": "ch2-pvd-surcharge-embankment",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 2 — Bấc thấm PVD (PDF tr. 62)",
                },
                {
                    "segment_index": 2,
                    "title": "Đắp gia tải trước & Quan trắc cố kết",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Khối đất đắp gia tải kết hợp lớp đệm cát phía trên làm tăng áp lực nước lỗ rỗng thặng dư, đẩy nước thoát vào bấc thấm và làm nền đạt độ cố kết yêu cầu trước khi thi công công trình chính.",
                    "page_number": 68,
                    "simulation_slug": "ch2-pvd-surcharge-embankment",
                    "simulation_stage": 4,
                    "camera_preset": "overview",
                    "avatar_state": "questioning",
                    "question_prompt": "Vì sao phải rải lớp đệm cát dày 40–50 cm kết hợp vải địa kỹ thuật phía trên đầu các bấc thấm PVD?",
                    "pause_for_question": True,
                    "source_ref": "Chương 2 — Gia tải trước (PDF tr. 68)",
                },
            ],
        },
        {
            "slug": "ch3-khoan-phut-man-chong-tham",
            "chapter_number": 3,
            "title": "Chương 3: Màn chống thấm Khoan phụt Ống Măng séc & Tampon kép",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 620,
            "objectives": [
                "Hiểu cấu tạo ống măng séc đục lỗ bọc màng cao su một chiều và ống tampon kép.",
                "Phân tích nguyên lý hình thành màn chống thấm dưới công trình thủy lợi và nhận diện sự cố.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Cấu tạo ống măng séc & Tampon kép",
                    "start_sec": 0.0,
                    "end_sec": 25.0,
                    "narration_text": "Trong nền cát sỏi rời rạc không giữ được thành hố khoan ổn định, kỹ thuật khoan phụt dùng ống măng séc bọc ống cao su co giãn một chiều cùng bộ tampon kép cô lập từng phân đoạn phụt vữa chính xác.",
                    "page_number": 146,
                    "simulation_slug": "ch3-sleeve-pipe-sand-gravel",
                    "simulation_stage": 2,
                    "camera_preset": "section",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 3 — Ống măng séc (PDF tr. 146)",
                },
                {
                    "segment_index": 2,
                    "title": "Hình thành màn chống thấm & Xử lý sự cố",
                    "start_sec": 25.0,
                    "end_sec": 48.0,
                    "narration_text": "Các hàng lỗ phụt lồng vào nhau tạo thành màn chắn thủy lực liên tục, hạ thấp gradien thấm và ngăn xói ngầm dưới chân đập.",
                    "page_number": 156,
                    "simulation_slug": "ch3-grouting-incidents-table37",
                    "simulation_stage": 3,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 3 — Sự cố khoan phụt (PDF tr. 156)",
                },
            ],
        },
        {
            "slug": "ch4-coc-khoan-nhoi-v3",
            "chapter_number": 4,
            "title": "Chương 4 (Flagship): Thi công & Kiểm tra chất lượng Cọc khoan nhồi BTCT",
            "lesson_mode": "standard_10_20m",
            "estimated_duration_sec": 780,
            "objectives": [
                "Làm chủ đầy đủ 9 bước thi công cọc khoan nhồi từ định vị ống vách đến nghiệm thu CSL/PIT.",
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
            "objectives": ["Tóm tắt 5 bước cốt lõi và ngưỡng QC bắt buộc khi thi công cọc khoan nhồi."],
            "segments": _flagship_ch4_segments()[:3],
        },
        {
            "slug": "ch5-bao-ve-ho-mong-do-thi",
            "chapter_number": 5,
            "title": "Chương 5: Giải pháp Bảo vệ Hố móng Đô thị & Tường Barrette",
            "lesson_mode": "deep_dive",
            "estimated_duration_sec": 840,
            "objectives": [
                "Nhận diện nguy cơ mất ổn định hố móng và ảnh hưởng tới công trình lân cận khi hạ mực nước ngầm.",
                "Phân tích ưu nhược điểm cừ Larsen, tường Barrette, hệ giằng chống và neo trong đất.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Phân tích hiện trạng hố móng & Công trình lân cận",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "Trong khu vực đô thị chật hẹp, hố móng sâu nằm sát nhà dân và đường giao thông đòi hỏi kiểm soát nghiêm ngặt chuyển vị ngang của tường vây và lún bề mặt vùng lân cận.",
                    "page_number": 240,
                    "simulation_slug": "ch5-deep-excavation-urban",
                    "simulation_stage": 1,
                    "camera_preset": "overview",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 5 — Hố móng đô thị (PDF tr. 240)",
                },
                {
                    "segment_index": 2,
                    "title": "Thi công đào phân tầng, giằng chống & neo đất",
                    "start_sec": 24.0,
                    "end_sec": 48.0,
                    "narration_text": "Đào đất theo từng đợt sâu hợp lý kết hợp lắp hệ giằng chống thép chữ H hoặc kéo căng neo đất dự ứng lực giúp giảm mô men uốn trong tường chắn và chống bùng đáy.",
                    "page_number": 255,
                    "simulation_slug": "ch5-ground-anchors",
                    "simulation_stage": 3,
                    "camera_preset": "section",
                    "avatar_state": "questioning",
                    "question_prompt": "Trước khi chốt phương án chống đỡ cho tình huống cuối Chương 5, cần bổ sung dữ liệu khảo sát địa kỹ thuật nào?",
                    "pause_for_question": True,
                    "source_ref": "Chương 5 — Tình huống thực hành (PDF tr. 255)",
                },
            ],
        },
        {
            "slug": "ch6-bim-iot-digital-twin",
            "chapter_number": 6,
            "title": "Chương 6: Ứng dụng BIM 4D, PLAXIS & Digital Twin Nền móng",
            "lesson_mode": "quick_3_5m",
            "estimated_duration_sec": 240,
            "objectives": [
                "Liên kết mô hình BIM 4D tiến độ thi công với hệ thống quan trắc lún nghiêng và áp lực nước lỗ rỗng.",
                "Phân biệt dữ liệu quan trắc giả lập giáo dục với kết quả phần tử hữu hạn PLAXIS kiểm định thực tế.",
            ],
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Mô hình BIM 4D & Kiểm tra xung đột",
                    "start_sec": 0.0,
                    "end_sec": 24.0,
                    "narration_text": "BIM 4D tích hợp trình tự thời gian thi công trực tiếp lên mô hình 3D nền móng, phát hiện sớm xung đột giữa đài cọc, tường vây và hệ thống đường ống kỹ thuật ngầm.",
                    "page_number": 274,
                    "simulation_slug": "ch6-bim4d-iot-digital-twin",
                    "simulation_stage": 2,
                    "camera_preset": "overview",
                    "avatar_state": "presenting",
                    "source_ref": "Chương 6 — BIM 4D (PDF tr. 274)",
                },
                {
                    "segment_index": 2,
                    "title": "Dashboard IoT Quan trắc & Digital Twin",
                    "start_sec": 24.0,
                    "end_sec": 44.0,
                    "narration_text": "Dữ liệu từ ống đo nghiêng inclinometer, áp lực kế và mốc lún được đồng bộ hóa về mô hình số công trường giúp kỹ sư cảnh báo sớm vượt ngưỡng an toàn.",
                    "page_number": 286,
                    "simulation_slug": "ch6-iot-dms-gis-monitoring",
                    "simulation_stage": 3,
                    "camera_preset": "front",
                    "avatar_state": "explaining",
                    "source_ref": "Chương 6 — IoT & Digital Twin (PDF tr. 286)",
                },
            ],
        },
    ]


def ensure_default_lessons_and_manifests(db: Session) -> dict[str, int]:
    """Idempotently seed core SmartLessons (Chapters 1-6) + SimulationManifests for all 45 simulations."""
    book = db.query(Book).filter(Book.slug == "cong-nghe-xu-ly-nen-mong").first()
    if not book:
        book = db.query(Book).first()
    if not book:
        return {"lessons_created": 0, "manifests_created": 0}

    ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    chapters = {c.chapter_number: c for c in db.query(Chapter).filter(Chapter.book_version_id == ver.id).all()} if ver else {}

    lessons_created = 0
    for bp in _chapter_seed_blueprints():
        existing = db.query(SmartLesson).filter(SmartLesson.slug == bp["slug"]).first()
        if existing:
            continue
        ch = chapters.get(bp["chapter_number"])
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
            changelog="Khởi tạo bài giảng V3.0 theo giáo trình gốc",
            is_published=True,
        )
        db.add(lv)
        db.flush()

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
                events_for_manifest.append({"timestamp_sec": ts, "event_type": "OPEN_BOOK_PAGE", "payload": {"pdf_page_index": seg.page_number}})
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

        build_and_store_sync_manifest(
            db,
            target_type="smart_lesson",
            target_id=lesson.id,
            audio_url=None,
            video_url=None,
            vtt_url=None,
            duration_sec=float(bp["segments"][-1]["end_sec"]) if bp["segments"] else 60.0,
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
                    else "Video baseline 960x540 không thoại — xếp hàng nâng cấp Full HD theo lộ trình V3."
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
