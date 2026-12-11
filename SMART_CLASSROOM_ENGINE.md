# SMART CLASSROOM ENGINE V3.0 (`SMART_CLASSROOM_ENGINE.md`)

## 1. Mục tiêu
Kết hợp **Giảng viên AI Minh Anh** + **Giáo trình số Neo trang PDF** + **Mô hình 3D WebGL (`THREE.AnimationMixer` & điều khiển bước thi công)** vào một **Event Timeline** đồng nhất trong [`classroom_engine.py`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/services/knowledge_engine/classroom_engine.py) và giao diện [`SmartClassroomPlayer.tsx`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/apps/web/src/components/classroom/SmartClassroomPlayer.tsx).

## 2. Mô hình Dữ liệu (`services/api/app/models.py`)
- **`SmartLesson`**: Định danh qua `id` và `slug` (không phụ thuộc cứng môn học), gắn `book_id`, `chapter_id`, kiểu bài giảng `lesson_mode` (`quick_3_5m`, `standard_10_20m`, `deep_dive`), `learning_objectives_json`, `review_status`, `expert_verified`.
- **`LessonVersion`**: Quản lý phiên bản bài giảng độc lập theo lần xuất bản.
- **`LessonSegment`**: Từng phân đoạn lời giảng gồm `segment_index`, `start_sec`, `end_sec`, `narration_text`, `page_number`, `highlight_target_json`, `simulation_slug`, `simulation_stage`, `camera_preset`, `avatar_state`, `avatar_video_url`, `question_prompt`, `pause_for_question`, `source_ref`.
- **`LessonTimelineEvent`**: 14 loại sự kiện chuẩn hóa (`OPEN_BOOK_PAGE`, `HIGHLIGHT_TEXT`, `SHOW_IMAGE`, `SHOW_FORMULA`, `OPEN_SIMULATION`, `SET_SIMULATION_STAGE`, `SET_CAMERA`, `FOCUS_OBJECT`, `PLAY_VIDEO`, `PAUSE_VIDEO`, `ASK_QUESTION`, `WAIT_FOR_RESPONSE`, `SHOW_HINT`, `RESUME_LESSON`).
- **`LectureSession`**: Lưu vết phân đoạn và thời điểm đang học của từng sinh viên để học tiếp liền mạch.

## 3. Hệ thống Bài giảng Đã Nạp (7 SmartLessons, Chương 1–6)
1. **Chủ lực Chương 4 (Đầy đủ 10–20p):** `ch4-coc-khoan-nhoi-v3` (*Chương 4 Mục 4.2: Công nghệ thi công cọc khoan nhồi BTCT*), 6 phân đoạn + điểm dừng câu hỏi kiểm tra tại bước hạ lồng cốt thép D1000 & neo trang `184–206`.
2. **Chủ lực Chương 4 (Học nhanh 3–5p):** `ch4-coc-khoan-nhoi-quick`.
3. **Chương 1 (`ch1-cau-tao-dat-va-chon-mong`):** Cấu tạo 3 pha của đất & phân biệt nền yếu / nền thấm (tr. 8–15).
4. **Chương 2 (`ch2-bac-tham-va-gia-tai`):** Công nghệ bấc thấm PVD kết hợp gia tải trước.
5. **Chương 3 (`ch3-man-chong-tham-ong-mang-sec`):** Khoan phụt vữa ống măng séc tạo màn chống thấm nền thấm.
6. **Chương 5 (`ch5-bao-ve-ho-mong-sau`):** Tường barrette & hệ thanh chống bảo vệ hố móng đô thị.
7. **Chương 6 (`ch6-bim-4d-plaxis-iot`):** Tích hợp BIM 4D, PLAXIS & quan trắc IoT nền móng.

## 4. Lesson Studio Builder & API (`/api/v1/classroom/*`)
- `GET /api/v1/classroom/lessons`: Sinh viên chỉ thấy bài giảng `approved`/`published` và thuộc sách hợp lệ; giảng viên có thể xem bản nháp (`include_drafts=true`).
- `POST /api/v1/classroom/lessons`: Cho phép giảng viên/quản trị viên tạo bài giảng mới qua [`LessonStudioBuilder.tsx`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/apps/web/src/components/classroom/LessonStudioBuilder.tsx) (tab trong `/teaching`), gắn neo trang PDF, mô hình 3D và Render trước từng phân đoạn (`POST /api/v1/classroom/segments/{segment_id}/render`).
- `POST /api/v1/classroom/sessions/{lesson_id}/progress`: Lưu tiến trình học của người dùng đã đăng nhập.
