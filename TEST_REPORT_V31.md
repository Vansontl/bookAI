# BÁO CÁO KIỂM THỬ TOÀN DIỆN TLU SMARTBOOK STUDIO V3.1 (`TEST_REPORT_V31.md`)

- **Nhánh phát triển:** `upgrade/v3-smart-learning` (nâng cấp từ commit tham chiếu `16d56b4f38de17d626555a17bd5586c8e7aafb03`, chưa merge vào `main`)
- **Môi trường kiểm thử thực tế:** Windows 11, NVIDIA RTX A3000 Laptop GPU (6 GB VRAM), Python 3.12 (`pytest 9.2.0`), Node + Vite `6.4.6` (`vitest 2.1.9`), Microsoft Edge / Chromium Playwright headless (`SwiftShader`), Blender `4.5.17 LTS`, `ffmpeg`/`ffprobe`.

---

## 1. Tổng hợp Kết quả Kiểm thử Tự động (Sau lần sửa cuối cùng)

### 1.1 Backend API & Bảo mật (`pytest tests\ -v`)
- **Kết quả:** **`29 passed, 1 warning in 15.94s`** (`0 failed`, `0 skipped`).
- **Phạm vi kiểm chứng:**
  - `tests/api/test_api_core.py` (**14 tests**): Health/branding, bảo vệ khách vãng lai, tìm kiếm giáo trình, bảo toàn 44 câu hỏi ôn tập & chặn lộ đáp án trọn vẹn trong trợ lý AI, Mindmap CRUD, AI Exam Coach & Oral Viva, 11 bộ kiểm thử công thức, 45 mô phỏng & 36 thiết bị, toàn vẹn 96 hotspot hình vẽ, phân quyền RBAC, đóng gói & chặn Zip-Slip, QR giảng dạy, ánh xạ 3D & YouTube, API phát âm thanh đọc sách.
  - `tests/api/test_avatar_v3.py` (**5 tests**): Chuẩn hóa từ điển phát âm chuyên ngành (giữ nguyên văn giáo trình), tách đoạn ngữ nghĩa, danh sách avatar & từ điển, streaming/cancel viseme, và **`test_viseme_rms_silence_gate_closes_mouth_on_pause_and_tail`** kiểm tra khóa im lặng RMS (`v = 0` khi khoảng lặng hoặc vượt cuối waveform).
  - `tests/api/test_classroom_v3.py` (**2 tests**): Kiểm tra đủ **18 bài học thông minh** trải đều 6 chương (`Ch.1: 3`, `Ch.2: 4`, `Ch.3: 3`, `Ch.4: 3`, `Ch.5: 3`, `Ch.6: 2`) kèm kiểm tra RBAC và xác minh `ffprobe` âm thanh + `.vtt` trên toàn bộ video trên đĩa.
  - `tests/api/test_scalability_multibook.py` (**1 test**): Khởi tạo, nạp sách và tái sử dụng học liệu trên cấu trúc đa giáo trình.
  - `tests/api/test_schemas_and_generators.py` (**2 tests**): Xác thực JSON Schema cho SceneSpec, Storyboard và SmartBook Manifest.
  - `tests/api/test_security_v3.py` (**3 tests**) & `tests/api/test_security_v31_remediation.py` (**2 tests**): Kiểm tra chuyên sâu `ensure_book_access` fail-closed (`403`), cô lập đơn vị (`academic_unit`), cô lập lớp học phần (`course`), chặn tự duyệt qua `PATCH /hotspots/{id}` (`422`), chặn nhảy cóc `draft -> published` (`409`), cô lập `/storage/*` zero-trust + streaming HTTP `206`, và lưu trữ bất biến `book_id/version_id/content_hash` kèm rollback phiên bản.

### 1.2 Frontend Unit / Smoke Tests (`npx vitest run`)
- **Kết quả:** **`1 passed (3 tests)`** trong **`751ms`**.
- **Build Production (`tsc -b && vite build`):** Thoát mã `0` trong `8.28s`, không lỗi TypeScript.

### 1.3 Kiểm thử E2E Đa thiết bị & Đồng bộ Thực tế (`tests/e2e/test_e2e_v31_comprehensive.py`)
- **Kết quả:** **`6/6` kịch bản PASS (`all_passed: true`)**, **`0` unexpected console errors**, **`0` page errors**, **`0` HTTP 500** (`tests/e2e/e2e_v31_report.json`).

| Hạng mục kiểm thử E2E V3.1 | Kết quả | Minh chứng đo được trực tiếp |
| :--- | :--- | :--- |
| Tách chunk lazy loading trang chủ `/` | **PASS** | `home_ms = 1182.3 ms`, tải `2` tệp JS (`index-CbPOXPXg.js`, `vendor_react-B9y0kKB7.js`), tổng truyền tải **`233 KB`** (không tải `vendor_three_core`, `vendor_r3f`, `vendor_pdf`, `vendor_charts`). |
| Điều khiển Avatar (`S \| M \| L`) & Dừng tức thì Reader | **PASS** | Chuyển kích thước `data-avatar-size` từ `sm` → `lg` → `md`; nút `Dừng đọc` tắt phát ngay (`stopped=True`). |
| Hỏi đáp AI & Luyện Vấn đáp (Viva) với Minh Anh | **PASS** | Truy vấn Bentonite trong Reader (`qa=True`) và chuyển sang Learning Hub Oral Viva (`viva=True`). |
| Smart Classroom 18 bài học & Đồng bộ Timeline thực tế | **PASS** | `lessons=18`; bấm `Tiếp` 3 lần đẩy đồng bộ `Mở Trang PDF 184 -> 188 -> 192 -> 195`, đổi trích đoạn nguyên văn (`classroom-synced-excerpt`) và nút Ẩn/Hiện lại trợ giảng (`hidden_restore=True`). |
| Virtual Lab phát video Full HD các chương 1, 2, 3, 5, 6 | **PASS** | Mở tab `Video 3D Blender` và phát lần lượt 5 mô phỏng mới dựng `1920×1080` (`ok=True`). |
| Giao diện đa thiết bị (Zero Horizontal Overflow) | **PASS** | `scrollWidth <= clientWidth` trên cả 4 route (`/`, `/classroom`, `/lab?sim=ch4-bored-pile-construction`, `/books/cong-nghe-xu-ly-nen-mong/read?page=10`) ở **iPhone `390×844`**, **Android `412×915`**, **Tablet `768×1024`** và **Desktop `1440×900`**. |

---

## 2. Năm Video Minh chứng Thực tế & Ảnh Chụp Đa Thiết Bị

- **Video quay màn hình E2E lưu cục bộ tại `test-results/v31_evidence/`** *(bị `.gitignore` loại trừ khỏi GitHub công khai vì chứa trang PDF giáo trình bản quyền và dữ liệu phiên người học)*:
  1. `demo1_reader_with_avatar.mp4` (`687.5 KB`) — Đọc sách cùng Avatar Minh Anh, đổi cỡ `S/M/L`, dừng đọc tức thì.
  2. `demo2_qa_avatar_lipsync.mp4` (`636.9 KB`) — Hỏi đáp chuyên ngành Bentonite & luyện vấn đáp Viva.
  3. `demo3_smart_classroom_ch4.mp4` (`690.2 KB`) — Lớp học Thông minh 18 bài giảng, đồng bộ timeline trang PDF 184→195 (cùng bài giảng Full HD MuseTalk PiP hoàn chỉnh tại `storage/videos/ch4_coc_khoan_nhoi_lecture.mp4`, `29,386.8 KB`).
  4. `demo4_blender_multichapter_hd.mp4` (`2,237.2 KB`) — Phát các video Blender Full HD mới dựng của Chương 1, 2, 3, 5, 6 trong Virtual Lab.
  5. `demo5_mobile_walkthrough.mp4` (`488.9 KB`) — Thao tác thực tế trên khung hình điện thoại iPhone `390×844`.
- **Ảnh chụp & Montage hợp lệ đính kèm tại `docs/v31_evidence/`:**
  - `blender_v31_hd_montage.jpg`, `v31_classroom_timeline_sync.png`, `v31_virtual_lab_hd.png`, `v31_mobile_home.png`, `v31_mobile_classroom.png`, `v31_mobile_lab.png`, `v31_tablet_classroom.png`.
