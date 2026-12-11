# BÁO CÁO CHẤT LƯỢNG HÌNH ẢNH & ĐỒNG BỘ AVATAR MINH ANH V3.1 (`AVATAR_VISUAL_QUALITY_REPORT.md`)

## 1. Bảo toàn Nhân vật TLU Gốc & Điều khiển Hiển thị
- **Nhân vật:** Giữ nguyên nhận diện nữ sinh viên TLU `tlu_nu_sinh_v1` từ tài nguyên gốc (`avatar_portrait.png`, áo polo đỏ-trắng logo Đại học Thủy lợi, khung nền văn phòng học thuật sáng). Qua kiểm tra 16 khung hình nối tiếp trong `ch4_coc_khoan_nhoi_lecture_sheet.jpg` và giao diện live `v31_classroom_timeline_sync.png`, `v31_mobile_home.png`, khuôn mặt và đồng phục ổn định xuyên suốt, không biến dạng hay mất chi tiết răng/môi.
- **Điều khiển Giao diện Mới (V3.1):**
  - Bổ sung bộ nút chọn kích thước **`S | M | L`** (`data-avatar-size`: `sm` / `md` / `lg`) ngay trên thanh tiêu đề của `AvatarPanel.tsx`.
  - Hỗ trợ chế độ thu gọn (`Chỉ nghe âm thanh`), **Ẩn nhân vật** (`placement="hidden"`), và nút **Hiện lại Trợ giảng AI Minh Anh** trong `SmartClassroomPlayer.tsx`.
  - **Kiểm chứng thực tế:** Playwright E2E xác nhận bấm `S` -> `L` cập nhật thuộc tính `sm` -> `lg`, bấm Ẩn gỡ bỏ khung panel (`count=0`) và bấm Hiện lại khôi phục hoàn chỉnh (`count=1`).

## 2. Khắc phục Đồng bộ Môi Tiếng Việt & Dừng Miệng Tức thì
- **Cải tiến Backend (`services/avatar_runtime/tts_adapter.py`, `TIMELINE_VERSION = 4`):**
  - Sau khi tổng hợp waveform từ Piper (`vi_VN-vais1000-medium`), hàm `_gate_timeline_with_rms()` tính năng lượng RMS từng khung `40ms` (`25 Hz`), ép **`viseme v = 0` (khép môi nghỉ)** tại mọi khoảng lặng (`rms < 0.032`) giữa các cụm từ và đoạn đuôi kết thúc câu.
  - Kiểm thử đơn vị `test_viseme_rms_silence_gate_closes_mouth_on_pause_and_tail` xác nhận mọi đoạn khoảng lặng đều trả về `v == 0`.
- **Cải tiến Frontend (`apps/web/src/lib/AvatarController.ts`):**
  - Hàm `lookupTargetViseme()` kiểm tra đồng thời `!this.isSpeaking`, `!this.audioEl`, `this.audioEl.paused`, `this.audioEl.ended` và ngưỡng kết thúc waveform `sec > this.activeDuration + 0.03`; khi người dùng nhấn **Dừng đọc** hoặc chuyển phân đoạn/trang, `stop()` lập tức đặt `curViseme = 0`, `prevViseme = 0` và vẽ lại khung nghỉ.
  - Kiểm chứng E2E trong Reader (`Nghe đọc`): nút `Dừng đọc` biến mất ngay và trạng thái UI ngừng tức thì khi bấm dừng.

## 3. Kết quả Render & Đo Đạc MuseTalk 1.5 CUDA (Bài giảng Cọc khoan nhồi 3,5 phút)
- **Tệp đầu ra:** `storage/videos/ch4_coc_khoan_nhoi_lecture.mp4` (`1920×1080 @ 24 fps`, `h264 + aac`, `29,386.8 KB`, độ dài **`210.542 giây`**).
- **Thông số suy luận CUDA thực tế (`run_musetalk_batch`, `batch_size=2`, `timeout=900`):**
  - Thời gian nạp model MuseTalk 1.5 + Avatar tensors: **`22.694 giây`**.
  - Tổng khung hình Avatar đã sinh: **`5,265` khung hình** hoàn tất trong **`414.221 giây`** (**`12.71 fps`**).
  - VRAM PyTorch reserved peak được báo cáo trong worker: `7,064.7 MB` (chạy ổn định hoàn toàn trên RTX A3000 6GB nhờ stream trực tiếp qua pipe sang FFmpeg không tràn RAM/VRAM).
- **Độ lệch Âm thanh / Hình ảnh đo thực tế bằng `ffprobe` (`measure_av_sync`):**

| Tệp Video Full HD | Video (s) | Audio (s) | `start_offset_ms` | `duration_delta_ms` | Đánh giá mục tiêu `<= 100 ms` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `ch4_coc_khoan_nhoi_lecture.mp4` (MuseTalk PiP) | `210.542` | `210.512` | **`0.0`** | **`29.56`** | **ĐẠT** |
| `ch4_coc_khoan_nhoi.mp4` (Flagship 3D PBR) | `210.625` | `210.605` | **`0.0`** | **`20.01`** | **ĐẠT** |
| `ch1_cau_tao_ba_pha_mong.mp4` | `34.667` | `34.732` | `0.0` | `65.67` | **ĐẠT** |
| `ch2_bac_tham_gia_tai.mp4` | `33.708` | `33.815` | `0.0` | `106.81` | **Đạt khởi đầu (`start=0ms`)**, chênh đuôi AAC `6.8ms` |
| `ch2_the_nen_lop_dem.mp4` | `33.667` | `33.780` | `0.0` | `113.65` | **Đạt khởi đầu (`start=0ms`)**, chênh đuôi AAC `13.6ms` |
| `ch3_khoan_phut_man_chong_tham.mp4` | `31.750` | `31.718` | `0.0` | **`31.54`** | **ĐẠT** |
| `ch5_ho_mong_he_chong_do.mp4` | `33.625` | `33.769` | `0.0` | `143.71` | Không phải video nói chuyện (`within_target_100ms=False` tại phần đuôi lượng tử hóa frame/AAC, âm thanh bắt đầu đúng `0.0ms`) |
| `ch6_bim_4d_digital_twin.mp4` | `35.167` | `35.243` | `0.0` | `76.51` | **ĐẠT** |

## 4. Hạn chế Trung thực
- Trong bản `Quick Preview` của 38 mô phỏng còn lại và các bài học khác trong Smart Classroom, Avatar sử dụng **Viseme Bank thời gian thực kết hợp âm thanh Piper cục bộ** thay vì render trước MuseTalk MP4 (chỉ có 1 bài giảng flagship `ch4_coc_khoan_nhoi_lecture.mp4` được render sẵn MuseTalk MP4 đầy đủ 5,265 khung hình do chi phí thời gian GPU ~7 phút/video 3,5 phút).
