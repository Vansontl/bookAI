# KIẾN TRÚC LIPSYNC ENGINE — TLU SMARTBOOK STUDIO V3.0 (`LIPSYNC_ENGINE.md`)

## 1. Thiết kế Lai 3 Chế độ (Hybrid Lipsync Pipeline)
Để đảm bảo nhân vật Minh Anh phát âm tiếng Việt chính xác trên máy trạm có GPU RTX A3000 6GB lẫn khi nhiều sinh viên truy cập đồng thời mà không quá tải GPU:

1. **Pre-rendered Mode (`prerender` — MuseTalk 1.5 CUDA):**
   - Dùng cho lời chào chuẩn, đoạn giảng cố định, bài giảng Smart Classroom và video bài giảng Blender PiP.
   - Chạy `musetalk_cli_worker.py` trong môi trường Python độc lập của `C:\TLUAI_V7_RUNTIME`, sử dụng `batch_size=2` để giữ mức VRAM vận hành ổn định trên RTX A3000 6GB (~3.4 GB steady `nvidia-smi` khi tạo khung hình).
   - Ghép luồng hình `h264` (`yuv420p`) + âm thanh `aac` vào cùng container MP4 kèm `-movflags +faststart` và phụ đề `.vtt`/`.srt` để dùng chung một đồng hồ media, tránh trôi âm-hình.
2. **Realtime Phoneme Viseme Bank (`viseme_bank` — CPU ~40–120 ms):**
   - Dùng cho đọc nguyên văn giáo trình theo yêu cầu (**Chế độ 3 – Nghe đọc sách**) và phần phản hồi nhanh khi hỏi đáp.
   - Piper TTS `1.9.0` cùng `onnx` tạo âm thanh WAV đồng thời trích xuất `phoneme_alignments` IPA chuẩn xác tới từng mẫu âm thanh.
   - `AvatarController.ts` lấy `audio.currentTime * 1000` làm đồng hồ chuẩn duy nhất, ánh xạ từng phoneme sang 7 nhóm viseme và kết xuất đè vùng miệng lên canvas ở tần số khung hình trình duyệt mà không phải chờ render MP4 từ GPU.
3. **Semantic Streaming Mode (`stream` — `/api/v1/avatar/stream`):**
   - `streaming_manager.py` tách câu trả lời dài thành các phân đoạn ngữ nghĩa hợp lý (`split_semantic_chunks`) trước khi tổng hợp tuần tự từng đoạn với `seq` ID, hỗ trợ hủy tức thì (`/api/v1/avatar/stream/{stream_id}/cancel`).

## 2. Từ điển Phát âm Địa kỹ thuật (`services/avatar_runtime/tts_pronunciation_dictionary.json`)
- Xử lý nhất quán trước khi đưa vào Piper TTS:
  - Chữ viết tắt: `BTCT` -> `bê tông cốt thép`, `PVD` -> `bấc thấm pê vê đê`, `PIT` -> `pê i tê`, `CSL` -> `siêu âm cọc xê ét lờ`, `BIM` -> `bim`, `PLAXIS` -> `pờ lắc xít`.
  - Thuật ngữ thi công: `Bentonite` -> `ben tô nai`, `Tremie` -> `tờ rê mi`, `Barrette` -> `ba rét`, `Kelly` -> `ke li`.
  - Đường kính và đơn vị: `đường kính D1000` -> `đường kính một nghìn mi li mét` (không lặp từ *đường kính*), `kN/m³` -> `ki lô niu tơn trên mét khối`, `MPa` -> `mê ga pát can`, `kPa` -> `ki lô pát can`.
- Toàn bộ chuẩn hóa chỉ gán cho `spoken_text`; `original_text` và nội dung sách gốc không bao giờ bị sửa đổi.

## 3. Cơ chế Đồng bộ Âm thanh & Hình ảnh
- API `measure_av_sync()` dùng `ffprobe` kiểm tra `start_time` của luồng audio/video và hiệu độ dài `|video_duration - audio_duration| * 1000` (ms).
- Kết quả đo thực tế chi tiết được tổng hợp tại [`LIPSYNC_TEST_REPORT.md`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/LIPSYNC_TEST_REPORT.md).
