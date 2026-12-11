# TÍCH HỢP NHÂN VẬT TRỢ GIẢNG AI TLU — `AVATAR_INTEGRATION.md`

## 1. Tái sử dụng Nguồn Nhân vật Chính thức (`storage/avatars/tlu_nu_sinh_v1/`)
- **Nguồn gốc kế thừa (chỉ đọc, không sửa đổi hệ thống gốc):** Tái sử dụng có chọn lọc tài nguyên nữ sinh viên TLU từ Google Flow tại `D:\TLU_AI_KIOSK_V2_0` và dữ liệu chuẩn bị khuôn mặt MuseTalk 1.5 từ `C:\TLUAI_V7_RUNTIME`.
- **Tuyệt đối không tự tạo nhân vật thay thế, không sao chép `.env`, cookie hoặc API token.**
- **Danh mục tệp đã đóng gói (`AVATAR_ASSET_INVENTORY.json`):**
  - Ảnh đại diện nhận diện: `/storage/avatars/tlu_nu_sinh_v1/avatar_portrait.png`.
  - Video trạng thái chuẩn `1280×720 @ 25 fps` H.264:
    - `greeting.mp4` (`10.0s`, `1,121,329 B`, đã loại bỏ âm thanh gốc `original_audio_stripped: true`).
    - `idle.mp4` (`8.0s`, `628,384 B`).
    - `listening.mp4` (`8.0s`, `834,664 B`).
    - `thinking.mp4` (`8.0s`, `821,546 B`).
    - `speaking.mp4` (`8.0s`, `952,559 B`).
    - `speaking_neutral.mp4` (`8.0s`, `1,160,277 B`).
  - Ngân hàng Viseme nội suy: `/storage/avatars/tlu_nu_sinh_v1/viseme_bank/idle/manifest.json` (`200` khung hình, `25.0 fps`, `7` nhóm khẩu hình) và `/storage/avatars/tlu_nu_sinh_v1/viseme_bank/speaking_neutral/manifest.json` (`200` khung hình, `25.0 fps`, `7` nhóm khẩu hình).
  - Gắn nhãn minh bạch **Trợ giảng AI** trên giao diện (`AvatarPanel.tsx`).

## 2. Kiến trúc Service Độc lập (`services/avatar_runtime/`) & API (`/api/v1/avatar/*`)
| Module | Trách nhiệm chính |
|---|---|
| `avatar_registry.py` | Đăng ký `tlu_nu_sinh_v1`, kiểm tra SHA-256 video, seed `Avatar`, `AvatarVersion`, `AvatarStateAsset`, `AvatarProfile` |
| `avatar_preparation.py` | Định vị `C:\TLUAI_V7_RUNTIME`, xác thực thư mục chuẩn hóa `tlu_avatar_v94_stream` / `tlu_avatar_v8` và viseme bank |
| `pronunciation.py` & `tts_pronunciation_dictionary.json` | Chuyển văn bản sách sang `spoken_text` chuẩn phát âm địa kỹ thuật mà **giữ nguyên 100% văn bản gốc** |
| `tts_adapter.py` | Chạy offline **Piper TTS (`piper-tts==1.9.0` + `onnx`)** với mô hình `vi_VN-vais1000-medium.onnx` trả về `phoneme_alignments` IPA + RMS envelope; dự phòng Edge TTS (`vi-VN-HoaiMyNeural`) khi được chọn |
| `lipsync_provider.py` & `musetalk_cli_worker.py` | Chế độ `prerender` (MuseTalk 1.5 CUDA trên GPU rời), `viseme_bank` (realtime qua Piper IPA), và `stream` (cắt đoạn theo ranh giới ngữ nghĩa) |
| `avatar_cache.py` | Bộ đệm đa khóa (`book_id`, `version_id`, `content_hash`, `avatar_version_id`, `voice_id`, `rate`, `engine_version`, `render_profile`, `access_scope`, `is_personal`) — không dùng lại cache cũ khi nội dung giáo trình thay đổi |
| `job_manager.py` & `runtime_health.py` | GPU Resource Scheduler ưu tiên `avatar_live` (1) → `avatar_short` (2) → `blender_preview` (3) → `blender_hq` (4), đo `nvidia-smi` & CPU/RAM thực |
| `avatar_renderer.py` & `playback_manifest.py` | Ghép PiP Tutor + nền 3D + phụ đề `.vtt`/`.srt` bằng FFmpeg và tạo `MediaSyncManifest` |

## 3. Avatar State Machine & 4 Chế độ Đọc (`AvatarController.ts`, `useAvatarTutor.ts`)
- Các trạng thái hỗ trợ: `greeting`, `idle`, `listening`, `thinking`, `preparing`, `speaking`, `explaining`, `presenting`, `questioning`, `waiting`, `clarifying`, `paused`, `interrupted`, `error`.
- **Chống xung đột âm thanh:** Khi người dùng bấm **Dừng**, chuyển trang hoặc đặt câu hỏi mới, `AvatarController.stop()` hủy mọi HTMLAudioElement, Video Pre-render đang phát và gọi `POST /api/v1/avatar/stream/{stream_id}/cancel`, chuyển trạng thái về `interrupted` → `idle`.
- **Quản trị nhân vật (`/avatar-studio`):** Cho phép giảng viên/quản trị viên kiểm tra sức khỏe GPU runtime, thử nghiệm phát âm từ điển kỹ thuật, quản lý cache và tải lên bổ sung video trạng thái Flow hợp lệ (`POST /api/v1/avatar/upload-state`, yêu cầu quyền `system_admin` hoặc biên tập viên).
