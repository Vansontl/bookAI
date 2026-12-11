# BÁO CÁO KIỂM THỬ TOÀN DIỆN PHIÊN BẢN V3.0 (`TEST_REPORT_V3.md`)

> Mọi kết quả **PASS** dưới đây được ghi nhận từ các lần chạy kiểm thử thực tế sau chỉnh sửa cuối cùng của từng phần mềm (`apps/web`, `services/api`, `services/avatar_runtime`, `blender`).

## 1. Môi trường Xác thực (`scripts/doctor.py`)
- **Hệ điều hành & Phần cứng:** Windows 11 (AMD64), CPU 12 lõi, RAM 63.2 GB, **NVIDIA RTX A3000 Laptop GPU (`6144 MiB` VRAM)**, driver `581.42`.
- **Công cụ:** Python `3.12.10` (`.venv`), Node `v24.19.0`, `npm 11.17.0`, **Blender `4.5.17 LTS`** (`BLENDER_EEVEE_NEXT`), **FFmpeg `9.0.2`**, **Piper TTS `1.9.0` + `onnx`**, **MuseTalk 1.5** (`C:\TLUAI_V7_RUNTIME`), Microsoft Word `WINWORD.EXE`.

## 2. Kết quả Chạy Kiểm thử Tự động Sau Chỉnh sửa Cuối

| Bộ kiểm thử | Lệnh chạy | Kết quả thực tế | Chi tiết minh chứng |
|---|---|---|---|
| **Backend Pytest Toàn hệ thống** | `.\.venv\Scripts\pytest.exe tests\ -v` | **26 passed, 0 failed** (`13.91s`) | `test_api_core.py` (14), `test_avatar_v3.py` (4), `test_classroom_v3.py` (2, gồm `test_all_videos_on_disk_have_voice_audio_and_vtt` kiểm chứng `46/46` MP4 có âm thanh `aac` + `.vtt`), `test_scalability_multibook.py` (1), `test_schemas_and_generators.py` (2), `test_security_v3.py` (3) |
| **Frontend Build & TypeScript** | `cd apps\web ; npx tsc -b ; npm run build` | **Exit 0** (`10.95s`) | 2,767 modules biên dịch sạch sang `apps/web/dist/` |
| **Frontend Unit Tests (Vitest)** | `cd apps\web ; npx vitest run` | **3 passed, 0 failed** (`754ms`) | `src/__tests__/smoke.test.tsx` (Hotspot `[0..1]`, badge mô phỏng, AudioChunk) |
| **Playwright V3 E2E (Desktop `1440×900` & Mobile `390×844`)** | `.\.venv\Scripts\python.exe tests\e2e\test_e2e_v3_comprehensive.py` | **13 passed, 0 failed (`all_passed: true`, `1m47s`)** | `tests/e2e/e2e_v3_report.json`: `unexpected_console_errors: 0`, `page_errors: 0`, `server_500s: 0`. Bao gồm RBAC backend `403`, Trang chủ V3 tinh giản, Auth Gate khách, 4 chế độ Đọc sách (3D, Tập trung, Nghe đọc nguyên văn, Học cùng AI), Smart Classroom 3D, Virtual Lab Chương 4 PiP Video, Vấn đáp Viva Minh Anh, Avatar Studio, Teaching Studio, Author Studio 7 bước, Admin Center, Mobile `home=(390<=390)`, `cls=(390<=390)`, `reader=(390<=390)` |
| **Ch.4 Flagship Blender + MuseTalk PiP + 44 Video có Thoại** | `render_ch4_flagship.py`, `build_ch4_flagship_lecture.py`, `add_voice_to_all_videos.py` | **Exit 0 (`46/46` MP4 có thoại)** | Ch.4 Full HD `1920×1080` (`143.39s`), `ch4_coc_khoan_nhoi_lecture.mp4` (`duration_delta_ms = 11.78 ms`, `1,965` frame MuseTalk GPU) + **44/44** video còn lại đều có Piper `aac` & `.vtt`/`.srt`/`mov_text` (`1m41s`, `start_offset_ms = 0.0 ms`) |

## 3. Trạng thái Đối chiếu các Mục tiêu Nâng cấp V3.0
1. **Giao diện hiện đại, đồng bộ Design System (`tokens.css` + `components/ui/`):** Đạt — đã kiểm chứng cả Light default & Mobile `390×844` `0px` overflow.
2. **SmartBook Reader 4 chế độ & Viva Voice Coach:** Đạt — kiểm chứng đọc nguyên văn, giảng giải trích dẫn trang, 6 chế độ hiển thị Avatar và Viva cùng Minh Anh.
3. **Tái sử dụng nhân vật nữ sinh viên TLU Google Flow & MuseTalk 1.5:** Đạt — tái sử dụng từ `D:\TLU_AI_KIOSK_V2_0` & `C:\TLUAI_V7_RUNTIME`, đạt `duration_delta_ms = 11.78 ms` (`<= 100 ms`) trên bài giảng `78.54s`.
4. **Nâng cấp đồ họa Blender Chương 4 Mục 4.2 + Thoại toàn bộ 46 Video + AnimationMixer WebGL:** Đạt — Full HD 1080p PBR + thuyết minh + PiP + GLB clip control cho Ch.4; **46/46 video MP4** trên hệ thống đều có thuyết minh tiếng Việt Piper & phụ đề `.vtt`/`.srt` (`44` cảnh nền vẫn giữ phân giải `960×540` chờ duyệt/nâng cấp hình ảnh nếu cần tại `KNOWN_ISSUES.md`).
5. **Smart Classroom Engine & Author Studio 7 bước:** Đạt — nạp đủ 7 `SmartLesson` Chương 1–6 + công cụ vẽ hotspot chữ nhật & polygon.
6. **Bảo mật RBAC, bản nháp & bất biến xuất bản:** Đạt — xác thực `401`/`403`/`409` bằng `test_security_v3.py` và E2E.
