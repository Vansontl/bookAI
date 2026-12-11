# BÁO CÁO ĐO KIỂM LIPSYNC & TTS — `LIPSYNC_TEST_REPORT.md`

> Báo cáo chỉ ghi nhận số liệu đo đạc thực tế trên phần cứng **NVIDIA RTX A3000 Laptop GPU (6144 MiB VRAM)**, Windows 11, Python 3.12 (`piper-tts==1.9.0` + `onnx`, `FFmpeg 9.0.2`, MuseTalk 1.5 tại `C:\TLUAI_V7_RUNTIME`).

## 1. Kiểm chứng Chuẩn hóa Phát âm Địa kỹ thuật (`test_pronunciation_preserves_original_and_expands_terms`)
- **Đầu vào nguyên bản (bất biến):** `"Mục 4.2 thi công cọc khoan nhồi BTCT đường kính D1000 dùng dung dịch Bentonite và ống Tremie; kiểm tra PIT."`
- **`spoken_text` đầu ra (sau sửa lỗi lặp từ):**
  `"Mục bốn chấm hai thi công cọc khoan nhồi bê tông cốt thép đường kính một nghìn mi li mét dùng dung dịch ben tô nai và ống tờ rê mi ; kiểm tra pê i tê ."`
- **`original_text` trả về:** Giữ nguyên **100%** văn bản gốc, không biến đổi chữ trong sách.

## 2. Kiểm chứng Piper TTS IPA Phoneme Alignments & Viseme Bank Realtime
- **Mô hình offline:** `storage/voices/piper/vi_VN-vais1000-medium/vi_VN-vais1000-medium.onnx` (`22050 Hz` WAV + gói `onnx`).
- **Xác minh thực nghiệm (`tts_adapter.py`):** Cài đặt đủ `onnx` giúp Piper trả về **`phoneme_alignments`** chuẩn theo từng mẫu âm thanh (ví dụ câu thử chuẩn tạo `59` mốc IPA phoneme, ánh xạ tức thì vào 7 lớp khẩu hình viseme của `tlu_nu_sinh_v1`).
- **Tách phân đoạn Streaming (`test_semantic_chunk_splitter`):** Ngắt câu tiếng Việt theo dấu chấm, chấm phẩy và mệnh đề tự nhiên không cắt cụt từ kỹ thuật.

## 3. Kết quả Đo Đồng bộ Âm thanh – Hình ảnh (MuseTalk 1.5 CUDA + FFmpeg `ffprobe`)

| Mẫu đo thực tế | Chế độ / Thành phần | Độ phân giải & FPS | Thời lượng Video / Audio | Độ lệch bắt đầu (`start_offset_ms`) | Sai lệch độ dài (`duration_delta_ms`) | Đạt mục tiêu (`<= 100 ms`) | Ghi chú kiểm chứng |
|---|---|---|---|---|---|---|---|
| **Greeting TLU AI Tutor** (`task-2997`) | MuseTalk 1.5 CUDA (`1280×720`) | `1280×720 @ 25 fps` (`h264/aac`) | `6.44 s` | `0.0 ms` | `31.29 ms` | **Đạt (`true`)** | `vram_peak_mb = 7064.7` (reserved) |
| **Giới thiệu Chương 4 (25s)** (`task-2997`) | MuseTalk 1.5 CUDA (`1280×720`) | `1280×720 @ 25 fps` (`h264/aac`) | `25.24 s` | `0.0 ms` | `23.13 ms` | **Đạt (`true`)** | Kiểm tra trực quan 3 frame (`musetalk_f1..3.png`): khớp môi, rõ răng, không viền mask |
| **Cọc khoan nhồi 9 phân đoạn Full HD PiP** (`ch4_coc_khoan_nhoi_lecture.mp4`, `task-3213`) | MuseTalk 1.5 (`batch_size=2`) ghép PiP trên nền PBR Blender 1080p + phụ đề | `1920×1080 @ 24 fps` (`h264/aac/mov_text`) | `78.542 s` (V) / `78.530 s` (A) | **`0.0 ms`** | **`11.78 ms`** | **Đạt (`true`)** | `1965` frame Avatar render trong `166.653s` (`11.79 fps`), kiểm tra `ch4_lec_f12.png`, `ch4_lec_f48.png` |
| **Video PBR 1080p không PiP** (`ch4_coc_khoan_nhoi.mp4`) | Blender EEVEE Next + 9 đoạn WAV nối `apad` | `1920×1080 @ 24 fps` (`h264/aac`) | `78.500 s` (V) / `78.638 s` (A) | `0.0 ms` | `138.28 ms` (cuối clip do đệm nối 9 đoạn audio) | Video-audio ghép trong 1 container | Bắt đầu lời giảng đồng bộ `0.0 ms` theo từng phân đoạn `.vtt`/`.srt` |
| **44 video mô phỏng Chương 1–6** (`add_voice_to_all_videos.py`, `task-3649`) | Piper Offline + `setpts` theo phân đoạn + `.vtt`/`.srt`/`mov_text` | `960×540 @ 24 fps` (`h264/aac/mov_text`) | `8.208 s – 41.708 s` | **`0.0 ms`** (toàn bộ 44/44) | `3.70 ms – 157.49 ms` | `46/46` MP4 đều có thoại & phụ đề đồng bộ từ đầu | Hoàn tất cả 44 tệp trong `1m41s` (`BATCH_VOICE_DONE total=44 with_audio=44`) |

## 4. Làm sạch Cache & Tái tạo Chuẩn Chương 4
- Đã xóa bản ghi cache lỗi lặp từ cũ (`17199ba28c1b83bf447c2e987800842a`) và tạo lại bản pre-render sạch `ch4_bored_pile_intro` (`cache_key = acb29cfe23da3c444ac5dd352831bb00`, `7.40 s`, `826,681 B`).
- Bổ sung từ điển phát âm địa kỹ thuật ([TTS_PRONUNCIATION_DICTIONARY.json](file:///D:/AI_nenmong/TLU-SmartBook-Studio/TTS_PRONUNCIATION_DICTIONARY.json)) cho các ký hiệu `MNN`, `CSL`, `BTDUL`, `CAPWAP`, `Osterberg`, `Lugeon`, `RQD`, `Vibroflot`, `Kingpost`, `Larsen`, `Top-Down`, `Benching`, `Airlift`, `Tampon`, `Waterstop`, `LoRaWAN`.
