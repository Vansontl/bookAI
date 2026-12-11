# TIÊU CHUẨN CHẤT LƯỢNG ĐỒ HỌA BLENDER & MÔ HÌNH 3D (`BLENDER_QUALITY_STANDARD.md`)

## 1. Kiến trúc Quy chuẩn Phân tầng Chất lượng (`SimulationManifest.quality_tier`)
Từ phiên bản V3.0, mọi mô hình trong hệ thống được chuẩn hóa theo ba cấp chất lượng minh bạch trong bảng `simulation_manifests` và tệp [`blender/render_profiles/profiles.json`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/blender/render_profiles/profiles.json):

| Hạng mục | `preview` (Baseline) | `learning_standard` | `high_quality` (Chủ lực V3.0) |
|---|---|---|---|
| **Độ phân giải Video** | `960×540` | `1280×720` | **`1920×1080` (Full HD 16:9)** |
| **Tốc độ khung hình** | `24 fps` | `24 fps` | **`24 fps`** (chuẩn codec H.264 `yuv420p` `-crf 19`) |
| **Âm thanh thuyết minh** | Không tiếng (baseline) | Có âm thanh AAC | **Piper TTS `vi_VN-vais1000-medium` + AAC `160 kbps` đồng bộ từng giai đoạn** |
| **Phụ đề** | `.vtt`/`.srt` cơ bản | `.vtt`/`.srt` | **`.vtt`, `.srt` + `mov_text` tích hợp trong MP4** |
| **Biên bản GLB WebGL** | Một track hoặc tham số | Tách nhóm cấu kiện | **Khối cảnh phân tầng đầy đủ node + hoạt ảnh tương thích `THREE.AnimationMixer`** |
| **Blender Samples (`EEVEE_NEXT`)** | `8` samples | `16` samples | **`16–32` samples + PBR Shader + Ánh sáng định hướng công trường** |

## 2. Yêu cầu Kỹ thuật Hình học & Địa kỹ thuật Bắt buộc
1. **Tiếp xúc bề mặt thực (Physical Grounding):** Toàn bộ xe máy thiết bị (`Rotary_Drilling_Rig`, `Crawler_Crane`, `Transit_Concrete_Mixer`), sàn thao tác và thanh dẫn đặt đúng trên mặt phẳng đất tự nhiên (`z = 0`), không lơ lửng hay xuyên khối phi lý.
2. **Đầy đủ cấu kiện đặc trưng theo giáo trình:**
   - Cọc khoan nhồi Chương 4 (`ch4_coc_khoan_nhoi`): Bắt buộc có lớp đất yếu + tầng đá/sỏi chịu lực có cao độ mực nước ngầm (`-2.20m`, `-6.80m`), **ống vách thép dẫn hướng có vòng cổ giữ (`Casing_Guide_Sleeve`)**, gầu khoan xoắn cần Kelly, hệ ống cấp hồi dung dịch Bentonite (`Slurry_ReturnPipe`), lồng cốt thép D1000 kèm con kê bê tông định tâm & ống siêu âm, ống **Tremie kín nước kèm nút cách ly (`Tremie_Stopper_Plug` tách rời chuyển động hạ khi đổ bê tông)**, và máng cấp bê tông từ xe trộn (`Mixer_Chute`) nối đúng phễu Tremie.
3. **Đồng bộ Trình xem WebGL (`Web3DViewer.tsx` + `SimulationRegistry.ts`):**
   - Hỗ trợ hai chế độ cho cảnh có `.glb`: **`GLB + AnimationMixer`** (chọn animation clip, tua giai đoạn, bật tắt lớp đất/thiết bị/lồng thép, bấm chuột kiểm tra chi tiết từng cấu kiện) và **`Tham số trực tiếp`** (3D tương tác theo 45 mô hình).
   - Cung cấp 4 góc nhìn cố định (`Tổng thể`, `Chính diện`, `Mặt cắt`, `Mặt bằng`) cùng mặt phẳng cắt địa chất (clipping plane).
