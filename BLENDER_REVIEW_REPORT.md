# BÁO CÁO KIỂM ĐỊNH CHẤT LƯỢNG MÔ HÌNH & VIDEO BLENDER (`BLENDER_REVIEW_REPORT.md`)

## 1. Kiểm toán Toàn bộ 45 Mô hình Baseline (Đợt nâng cấp V3.0)
Quét toàn bộ thư mục `storage/videos/` bằng `ffprobe` trước khi nâng cấp cho thấy:
- **Tổng số cảnh 3D nền tảng:** `45` mô hình trải rộng Chương 1 đến Chương 6.
- **Tình trạng baseline ban đầu trước V3.0:** Toàn bộ `45/45` video gốc ở mức `960×540 @ 24 fps`, thời lượng ngắn (`6.79s – 7.29s`), **`0/45` có âm thanh thuyết minh tiếng Việt**.
- **Sau đợt hoàn thiện thoại hàng loạt (`add_voice_to_all_videos.py`):** Cả **`44/44` video nền còn lại** đã được tái điều chỉnh nhịp theo từng bước `Simulation.steps_json`, bổ sung giọng thuyết minh tiếng Việt chuẩn địa kỹ thuật từ **Piper TTS offline (`vi_VN-vais1000-medium`)** (`aac 96 kbps`, `start_offset_ms = 0.0 ms`, `8.21s – 41.71s`), phụ đề `.vtt`/`.srt` và `mov_text` (`VIDEO_CATALOG.json`: **`with_audio_count: 46 / 46`**).
- **Các lỗi hình học/trình bày ghi nhận khi kiểm tra trực quan (`scratch/audit_ch1..ch6.png`):**
  - Chương 2: Lớp đệm cát nhô rìa nhẹ ngoài khối địa tầng.
  - Chương 4 (`ch4_coc_khoan_nhoi` baseline): Thiếu vòng dẫn hướng đầu ống vách, nút cách ly dính cứng vào ống Tremie thay vì tách rời chuyển động khi đổ bê tông, thiếu ống hồi dung dịch Bentonite, bố cục camera chặt và không có thuyết minh.
  - Trên WebGL Viewer cũ: Khối GLB mới phát 1 animation track tổng thay vì đồng bộ đa giai đoạn theo `THREE.AnimationMixer`.

## 2. Kết quả Nâng cấp Chủ lực Chương 4 — Mục 4.2 Cọc khoan nhồi (`ch4_coc_khoan_nhoi`)
Thực thi qua [`geotech_generators.py`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/blender/asset_generators/geotech_generators.py), [`render_ch4_flagship.py`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/blender/pipeline/render_ch4_flagship.py) và [`build_ch4_flagship_lecture.py`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/scripts/build_ch4_flagship_lecture.py):
- **Nâng cấp hình học thực tế (`geotech_generators.py`):**
  - Bổ sung vòng cổ dẫn hướng miệng hố **`Casing_Guide_Sleeve`**.
  - Tách độc lập **`Tremie_Stopper_Plug`** khỏi phễu Tremie để mô phỏng đúng nguyên lý đẩy nút cách ly xuống đáy hố khi bắt đầu đổ bê tông.
  - Căn chỉnh **`Mixer_Chute`** nối trực tiếp từ xe trộn bê tông tới phễu Tremie và bổ sung đường ống **`Slurry_ReturnPipe`** hồi dung dịch Bentonite.
- **Kết quả kết xuất thực tế trên Blender 4.5.17 LTS (`BLENDER_EEVEE_NEXT`):**
  - `storage/models/ch4_coc_khoan_nhoi/frames_hd/frame_0001..0180.png`: **180 khung hình `1920×1080` Full HD** hoàn tất trong `143.39s` (~`0.71s/frame`), xuất đủ `scene.blend`, `model.glb`, `preview.webp`, `thumbnail.webp`.
  - **`storage/videos/ch4_coc_khoan_nhoi.mp4`:** `1920×1080 @ 24 fps`, `h264` + âm thanh **Piper `vi_VN-vais1000-medium` AAC** (9 phân đoạn giảng theo giáo trình), `78.50s` (`22,186,114 B`), phụ đề `ch4_coc_khoan_nhoi.vtt` & `.srt`, độ lệch bắt đầu `start_offset_ms = 0.0 ms`.
  - **`storage/videos/ch4_coc_khoan_nhoi_lecture.mp4`:** Phiên bản kết hợp **TLU AI Tutor Minh Anh (MuseTalk 1.5 CUDA)** dạng cửa sổ góc dưới phải trên nền video PBR 1080p, `1920×1080 @ 24 fps`, `78.54s` (`14,406,246 B`), tích hợp sẵn phụ đề `mov_text`, **độ lệch A/V đo thực tế `duration_delta_ms = 11.78 ms`** (`start_offset_ms = 0.0 ms`, đạt chuẩn `<= 100 ms`).
- **Kiểm tra trực quan ảnh trích xuất:** Đã mở kiểm tra `preview.png`, `frame_0090.png`, `frame_0175.png` và 2 khung hình từ video bài giảng (`ch4_lec_f12.png`, `ch4_lec_f48.png`): sắc nét, đúng vị trí hạ lồng thép/đổ bê tông, phụ đề và khung hình Minh Anh rõ mặt, không biến dạng cổ áo TLU.

## 3. Nâng cấp Trình xem WebGL & Phân cấp Manifest 45 Mô hình
- Tạo [`SimulationRegistry.ts`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/apps/web/src/components/three/SimulationRegistry.ts) tách gọn 45 bộ sinh tham số; nâng cấp [`Web3DViewer.tsx`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/apps/web/src/components/Web3DViewer.tsx) hỗ trợ `THREE.AnimationMixer` cho `.glb`, tua clip, bật/tắt lớp địa chất/thiết bị và bấm kiểm tra cấu kiện.
- Toàn bộ 45 mô hình có bản ghi `SimulationManifest` và `AnimationClip` đồng bộ thời lượng khớp thuyết minh xuất tại [`SIMULATION_MANIFESTS.json`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/SIMULATION_MANIFESTS.json): Chương 4 chủ lực gắn cờ `high_quality` (`published`, Full HD 1080p PBR + Avatar PiP), 44 cảnh còn lại có đầy đủ thoại tiếng Việt `24 fps` ở mức phân giải hình `960×540` và giữ trạng thái chờ thẩm định chuyên môn (`preview`, `pending_review`).
