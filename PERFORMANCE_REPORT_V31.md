# BÁO CÁO HIỆU NĂNG HỆ THỐNG TLU SMARTBOOK STUDIO V3.1 (`PERFORMANCE_REPORT_V31.md`)

Số liệu thực nghiệm đo trực tiếp trên cùng phần cứng phát triển (**NVIDIA RTX A3000 Laptop GPU 6,144 MiB**, Python 3.12, Node + Vite `6.4.6`) trước và sau đợt tối ưu hóa V3.1.

---

## 1. Tối ưu Hóa Gói Frontend (`apps/web`) — Trước và Sau V3.1

### 1.1 Cải tiến Đã Thực hiện
- Chuyển 11 trang chức năng trong `apps/web/src/App.tsx` sang `React.lazy()` + `<Suspense fallback={<LoadingState />}>`, chỉ giữ trang chủ `LibraryPage` tải tức thì.
- Chuyển cấu hình `build.rollupOptions.output.manualChunks(id)` trong `apps/web/vite.config.ts` sang hàm định tuyến theo mô-đun (đưa `preload-helper`, `commonjsHelpers`, `react`, `react-dom`, `react-router`, `scheduler`, `use-sync-external-store`, `@babel/runtime` về `vendor_react`, tách riêng `vendor_three_core`, `vendor_r3f`, `vendor_pdf`, `vendor_charts`).
- Thay `import * as echarts from "echarts"` bằng tree-shaking `echarts/core` (`LineChart`, `BarChart`, `GridComponent`, `TooltipComponent`, `LegendComponent`, `CanvasRenderer`) trong `VirtualLabPage.tsx`.

### 1.2 Bảng So sánh Kích thước Bundle & Tải Trang Thực tế

| Chỉ số đo thực tế | Trước tối ưu (V3.0 — `PERFORMANCE_REPORT.md`) | Sau tối ưu (V3.1) | Mức cải thiện |
| :--- | :---: | :---: | :---: |
| Entry chunk `index-*.js` (minified / gzip) | `779.88 kB` / `201.86 kB` (`~778 kB`) | **`67.26 kB`** / **`18.07 kB`** | **-91.4%** |
| `vendor_charts-*.js` (ECharts) | `1,036.32 kB` / `343.39 kB` | **`501.60 kB`** / **`168.27 kB`** | **-51.6%** |
| Nhóm Three.js (`vendor_three` gộp vs tách) | `1,065.09 kB` / `296.65 kB` | Tách thành `vendor_three_core` (`688.05 kB` / `177.46 kB` gzip) + `vendor_r3f` (`225.01 kB` / `70.56 kB` gzip) | Không tải tại `/` |
| Lượng JS tải khi mở trang chủ `/` (E2E Chromium) | `1,125 KB` (tải kèm `vendor_r3f` & `vendor_three_core`) | **`233 KB`** (`2` tệp: `index` + `vendor_react`, `home_ms = 1,182.3 ms`) | **-79.3%** |
| Tốc độ build + Vitest | `tsc + vite build` `11.33s–21.43s` | **`tsc + vite build` `8.28s`**, Vitest `3 tests` trong **`751ms`** | **~27% nhanh hơn** |

---

## 2. Hiệu năng Kết xuất Blender 4.5.17 LTS (`BLENDER_EEVEE_NEXT`, GPU RTX A3000)

- **Batch kết xuất Full HD `1920×1080` V3.1 (`task-4111`, tổng thời gian `9m 9s`):**
  - **Flagship Chương 4 (`ch4_coc_khoan_nhoi`):** `360` khung hình `1920×1080`, `12` samples PBR (~`0.62–0.65 giây/khung hình`) + xuất `scene.blend` + `model.glb` Draco.
  - **6 mô phỏng đa chương (`render_v31_hd_batch.py`, `96` khung hình/cảnh `1920×1080`, `10` samples):** hoàn tất khoảng **`~43 giây/cảnh`** (`ch6_bim_4d_digital_twin` đo trực tiếp `43.05s` cho `96` khung hình -> `~0.42s/frame`).
- **Tạo Contact Sheet (`generate_contact_sheets.py`):** `46` contact sheet `16` khung hình `4×4` + xuất `BLENDER_QUALITY_MATRIX.xlsx` hoàn tất trong **`72 giây`** (`1m 12s`).

---

## 3. Hiệu năng MuseTalk 1.5 CUDA cho Video Bài giảng 3,5 phút

- **Tải model MuseTalk 1.5 (`model_load_seconds`):** **`22.694 giây`**.
- **Suy luận `5,265` khung hình (`210.5s` audio, `batch_size=2`):** **`414.221 giây`** (`~6 phút 54 giây`), tốc độ ổn định **`12.71 fps`** (`vram_peak_mb` PyTorch allocator report `7,064.7 MB`, truyền thẳng frame BGR24 qua FFmpeg pipe thành MP4 không lưu ảnh tạm ra đĩa).
- **Tổng thời gian pipeline `build_ch4_flagship_lecture.py` + ghép audio:** `8m 52s` (đã mở rộng `timeout=900s` trong `lipsync_provider.py` cho video dài 3–5 phút).

---

## 4. Tốc độ Bộ Kiểm thử Hệ thống
- **`pytest tests\ -v` (`29 tests`):** **`15.94 giây`** (`0 failed`, `0 skipped`).
- **Playwright Multi-Device E2E (`6` kịch bản gồm quay 5 video demo MP4 + kiểm tra iPhone/Android/Tablet/Desktop):** **`3m 45s`**.
