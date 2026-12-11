# NHẬT KÝ THAY ĐỔI PHIÊN BẢN V3.0 (`CHANGELOG_V3.md`)

Phát triển trên nhánh riêng `upgrade/v3-smart-learning` xuất phát từ bản kiểm toán `980410f3dc559646b28098fde388f296ed670e21`.

## Những Cải tiến Chính ở Phiên bản V3.0
- **Kiến trúc & Bảo mật Nền tảng:**
  - Bổ sung 22 bảng V3.0 (`avatars`, `avatar_versions`, `avatar_state_assets`, `avatar_profiles`, `avatar_preparation_cache`, `voice_profiles`, `narration_scripts`, `narration_segments`, `avatar_render_jobs`, `avatar_render_outputs`, `avatar_media_cache`, `smart_lessons`, `lesson_versions`, `lesson_segments`, `lesson_timeline_events`, `lecture_sessions`, `dialogue_sessions`, `dialogue_messages`, `media_sync_manifests`, `simulation_manifests`, `animation_clips`, `gpu_job_queue`) trong `models.py` + `migrations/002_v3_smart_learning.sql`.
  - Siết RBAC tuyến biên tập/sản xuất/giảng dạy (`/api/v1/factory/*`, `/api/v1/teaching/*`, `/api/v1/studio/*`, `/api/v1/admin/*`, `/api/v1/classroom/*` ghi/xuất bản), cô lập học liệu nháp khỏi sinh viên, khóa phiên bản sách đã xuất bản (immutable) và hỗ trợ sao lưu/khôi phục snapshot SQLite.
  - Vá bộ xuất PDF tiếng Việt sang font Unicode TTF không bị lỗi dấu (`exporters.py`).
- **Hệ thống Thiết kế & Tái cấu trúc UI/UX (`apps/web`):**
  - Xây dựng [`tokens.css`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/apps/web/src/styles/tokens.css) chuẩn nhận diện TLU (xanh `#0b4f8a`, đỏ nhấn `#b71c1c`, font `Be Vietnam Pro`, chế độ Sáng mặc định + Tối) và bộ component `apps/web/src/components/ui/`.
  - Phân tách menu rõ ràng giữa Sinh viên, Giảng viên và Quản trị viên; tinh giản Trang chủ sinh viên; bổ sung BottomSheet trên mobile ở màn đọc sách.
- **TLU AI Tutor (`Minh Anh`) & Hybrid Lipsync (`services/avatar_runtime/`):**
  - Tái sử dụng nguyên vẹn hình ảnh/video nhân vật nữ sinh viên TLU Google Flow từ `D:\TLU_AI_KIOSK_V2_0` và chuẩn hóa MuseTalk 1.5 từ `C:\TLUAI_V7_RUNTIME`.
  - Tích hợp Piper TTS offline (`piper-tts==1.9.0` + `onnx` IPA `phoneme_alignments`), từ điển phát âm địa kỹ thuật, MuseTalk 1.5 CUDA pre-render (`duration_delta_ms = 11.78–31.29 ms`), GPU Scheduler ưu tiên theo 4 mức và trang quản trị `/avatar-studio`.
- **SmartBook Reader 4 Chế độ & Viva Voice (`ReaderPage.tsx`, `ReaderTutorPanel.tsx`, `AiExamCoachPanel.tsx`):**
  - Chuẩn hóa 4 chế độ đọc: *Sách 3D*, *Tập trung*, *Nghe đọc* (nguyên văn + highlight từng câu + tự chuyển trang), *Học cùng AI* (giảng giải có dẫn nguồn, hỏi đáp giọng nói Web Speech `vi-VN`, 6 vị trí hiển thị nhân vật).
- **Smart Classroom Engine (`/classroom`) & Nâng cấp Blender Flagship Chương 4:**
  - Nạp 7 `SmartLesson` bao phủ cả 6 chương; đồng bộ chuyển phân đoạn bài giảng với `Web3DViewer` (`THREE.AnimationMixer` trong `SimulationRegistry.ts`).
  - Nâng cấp cảnh **Ch.4 Mục 4.2 Cọc khoan nhồi (`ch4_coc_khoan_nhoi`)** lên Full HD `1920×1080 @ 24 fps` PBR có thuyết minh Piper + phụ đề `.vtt`/`.srt` và phiên bản ghép PiP Minh Anh `ch4_coc_khoan_nhoi_lecture.mp4`.
  - Tổng hợp giọng đọc tiếng Việt chuyên ngành (Piper `vi_VN-vais1000-medium` + từ điển phát âm mở rộng) cùng phụ đề `.vtt`/`.srt` & `mov_text` cho **100% (`44/44`) video mô phỏng còn lại** (`scripts/add_voice_to_all_videos.py`), nâng tổng số video có thoại trên hệ thống lên **`46/46`**.
- **Author Studio 7 Bước & Virtual Lab Cải tiến:**
  - Bổ sung công cụ vẽ hotspot đa giác (polygon) & chữ nhật + tinh chỉnh vị trí trên trang sách, lọc mô phỏng theo chủ đề và ẩn tab trống trong `VirtualLabSimsWorkspace.tsx`.
