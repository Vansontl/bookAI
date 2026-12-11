# BÁO CÁO HIỆU NĂNG HỆ THỐNG V3.0 (`PERFORMANCE_REPORT.md`)

Toàn bộ số liệu dưới đây được thu thập trực tiếp từ phần mềm và phần cứng thực nghiệm trong môi trường phát triển (**NVIDIA RTX A3000 Laptop GPU 6144 MiB**, Python 3.12, Node Vite 6.4.6):

## 1. Hiệu năng Đóng gói Frontend (`apps/web`)
- **`npx tsc -b && npm run build`:** Biến đổi **2,767 modules** hoàn tất trong **`11.33s` – `21.43s`** tạo gói `dist/`.
- Chú ý tối ưu hóa: Một số chunk chuyên dụng (`vendor_three` ~`1,065 kB`, `vendor_charts` ~`1,036 kB`, `index` ~`778 kB`) lớn hơn ngưỡng `500 kB` mặc định của Vite — nên phân tách tiếp bằng `React.lazy()` ở lộ trình sau (`KNOWN_ISSUES.md`).

## 2. Hiệu năng Kết xuất Blender 4.5.17 LTS (`BLENDER_EEVEE_NEXT`)
- **Cảnh chủ lực Chương 4 (`ch4_coc_khoan_nhoi` `1920×1080`, 16 samples PBR):**
  - Toàn bộ **180 khung hình Full HD + xuất `scene.blend` + `model.glb` + `preview.webp` + `thumbnail.webp`** hoàn tất trong **`143.39 giây`** (tốc độ render ổn định **`~0.71 giây/khung hình`** sau khi nạp scene ban đầu).

## 3. Hiệu năng Avatar Runtime & Tài nguyên GPU (MuseTalk 1.5 CUDA)
- **Thử nghiệm dài hạn trên bài giảng 9 phân đoạn (`78.54s`, `1,965` khung hình, `batch_size=2`):**
  - Thời gian nạp model MuseTalk 1.5 lần đầu: **`24.356 giây`**.
  - Tốc độ tạo khung hình trung bình: **`11.79 fps`** (`166.653 giây` tổng cho `1,965` khung hình).
  - Bộ nhớ VRAM đo trực tiếp qua `nvidia-smi` trong lúc sinh khung hình: **`3,395 MiB / 6,144 MiB`** (~`55%` dung lượng VRAM vật lý trên RTX A3000 6GB; thống kê reserved peak của tiến trình PyTorch con báo cáo `7,064.7 MB`). Nhờ giữ `batch_size=2` và GPU Resource Scheduler (`job_manager.py`), máy không gặp lỗi `CUDA out of memory`.
- **Chế độ Viseme Bank + Piper Offline (Realtime):** Không chiếm GPU VRAM; `phoneme_alignments` sinh ra trực tiếp trên CPU cho phản hồi tức thì khi đọc nguyên văn và hỏi đáp.

## 4. Tốc độ Bộ Kiểm thử Backend
- **`pytest tests/api -v`:** **25 test cases** (Core API + Security V3 + Avatar V3 + Classroom V3 + Scalability + Schemas) hoàn tất trong **`15.25 giây`**.
