# TLU SMARTBOOK STUDIO
**Intelligent Interactive Textbook and Virtual Learning Platform — Version 3.2 (candidate)**

> *Đọc để hiểu – Quan sát để nhớ – Thực hành để vận dụng.*

- **Đơn vị đào tạo:** Trường Đại học Thủy lợi
- **Nhóm phát triển:** PentaMind
- **Giảng viên hướng dẫn:** TS. Nguyễn Văn Sơn, PGS.TS. Đồng Kim Hạnh
- **Giáo trình triển khai đầu tiên:** *Công nghệ xử lý nền móng* (6 chương, 296 trang PDF, 367 mục/tiểu mục, 96 hình ảnh, 59 bảng biểu, 59 công thức, 44 câu hỏi ôn tập + 1 bài tập tình huống Chương 5).

## 8 Phân hệ Tích hợp

1. **SmartBook Digital Library** — Thư viện giáo trình số đa ngành với bìa sách 3D, lọc học phần/ngành, thư viện học liệu dùng chung.
2. **SmartBook Reader** — Trình đọc sách lật trang 3D (`PDF.js` + góc cong kéo tay + âm thanh tùy chọn mặc định tắt), phóng to vector 50–400%, hệ thống Hotspot tọa độ chuẩn hóa `[0..1]`, tìm kiếm tiếng Việt có dấu & không dấu, sổ tay & đánh dấu trang (`IndexedDB` + SQL).
3. **SmartBook Author Studio** — Trình hướng dẫn 8 bước nhập `.docx`/`.pdf` lưu bất biến SHA-256, kéo vẽ hotspot trực quan trên PDF, ma trận độ bao phủ học liệu, quy trình kiểm duyệt (`Nháp → Chờ duyệt → Đã duyệt → Phát hành`), gói `.smartbook.zip`, xuất/nhập công việc Antigravity offline.
4. **SmartBook 3D Factory (Blender 4.5.17 LTS)** — Đường ống tự động hóa Blender Python `bpy` + SceneSpec JSON Schema + Storyboard JSON Schema + Bộ sinh tham số địa kỹ thuật + Render Worker chạy nền kết xuất `.blend`, `.glb`, `.mp4`, `.webp`, `.vtt`/`.srt`, `narration.txt`.
5. **SmartBook Virtual Lab** — Trình xem 3D WebGL (`Three.js` / `React Three Fiber`) có cắt lớp X/Y/Z, so sánh song song 2 mô hình, dự phòng 2D mặt cắt, Bộ tính công thức Cấp 2 kiểm chứng không dùng `eval()`, Bài tập tình huống Chương 5 và Dashboard BIM 4D / IoT Chương 6 ghi nhãn mô phỏng rõ ràng.
6. **SmartBook AI Learning** — Trợ lý AI bám sát ngữ cảnh trang đang đọc, hoạt động 100% không cần API trả phí (`offline_curated`) hoặc kết nối Ollama/OpenAI/Gemini hợp lệ, cơ chế không giải bài hộ 44 câu hỏi (gợi ý 3 cấp độ), từ điển song ngữ, 6 sơ đồ tư duy tương tác, ngân hàng luyện tập bổ sung.
7. **SmartBook Teaching Studio** — Chế độ máy chiếu toàn màn hình kèm bút vẽ bảng trực tiếp, Lesson Plan Builder xuất `.pptx`, `.docx`, `.pdf`, mã QR SVG, quản lý lớp & nhập danh sách Excel.
8. **SmartBook Admin Center** — Cấu hình động thương hiệu/logo/màu sắc/AI không mã hóa cứng, phân quyền RBAC 4+ vai trò, kiểm soát truy cập sách, audit logs, xuất sổ tay Excel chuyên gia rà soát.

## Khởi chạy Nhanh (Local Windows)

- **Cách 1 (Khuyên dùng):** Nhấp đúp chuột vào [start_TLU_SmartBook.bat](start_TLU_SmartBook.bat) (tự kiểm tra môi trường, chọn cổng khả dụng `8000`–`8010`, khởi động ứng dụng và tự mở trình duyệt).
- **Cách 2 (Chế độ phát triển Vite HMR + Backend):** Chạy [start_dev.bat](start_dev.bat) (mở FastAPI tại cổng `8000` và Vite dev server tại cổng `5173`).
- **Cách 3 (PowerShell):**

```powershell
cd D:\AI_nenmong\TLU-SmartBook-Studio
.\scripts\setup.ps1
.\scripts\start_local.ps1
```

Xem thêm chi tiết tại: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md), [USER_GUIDE_VI.md](USER_GUIDE_VI.md), [AUTHOR_GUIDE_VI.md](AUTHOR_GUIDE_VI.md), [BLENDER_PIPELINE.md](BLENDER_PIPELINE.md).

## Lưu ý Bản quyền & Dữ liệu trên Repository Công khai (Gói B)

Repository công khai chứa **toàn bộ mã nguồn nền tảng** cùng **hệ thống mô hình 3D tự dựng (`storage/assets/`, `storage/figure_models/`, `storage/models/` trừ file backup `.blend1`, và `storage/videos/*.mp4`)**. Để tôn trọng bản quyền xuất bản, 6 tệp giáo trình gốc (`.docx`), tệp PDF sách gốc, ảnh trích xuất từ sách, dữ liệu trích xuất toàn văn (`content/`), file âm thanh đọc sách (`storage/audio/`), tệp `.env` và cơ sở dữ liệu cục bộ (`tlu_smartbook.db`) **không** được đưa lên repository.

Để triển khai đầy đủ với bộ giáo trình trên máy cá nhân / máy trường:
1. Sao chép `.env.example` thành `.env` và cấu hình `JWT_SECRET_KEY`, `BLENDER_EXECUTABLE` cùng mật khẩu khởi tạo (`SEED_*_PASSWORD`).
2. Đặt 6 tệp `.docx` gốc hợp lệ vào `source_documents/foundation_engineering/`.
3. Chạy lần lượt `scripts/convert_docx_to_pdf.py`, `scripts/run_inventory_and_verify_pdf.py`, `scripts/seed_foundation_book.py`, `scripts/seed_content_data.py` và `scripts/pregenerate_book_audio.py`.

## V3.2 – bản nâng cấp độc lập ChatGPT
Xem [V32_CHATGPT_CHANGELOG.md](V32_CHATGPT_CHANGELOG.md). Chưa merge vào main; cần chạy kiểm thử tại môi trường triển khai V3.1 trước khi sử dụng chính thức.
