# TASKS CHECKLIST — TLU SMARTBOOK STUDIO

- [x] Bảo toàn 6 tệp DOCX gốc trong `source_documents/foundation_engineering/` với SHA-256.
- [x] Chuyển đổi toàn bộ 6 chương qua MS Word COM sang `storage/pdf/foundation_engineering/` (296 trang PDF).
- [x] Kiểm kê tự động ra `CONTENT_INVENTORY.json`, `CONTENT_COVERAGE.xlsx`, `CONTENT_REVIEW.md`.
- [x] Tạo bộ khởi chạy Windows `.bat` một nhấp chuột (`start_TLU_SmartBook.bat`, `start_dev.bat`, `scripts/launcher_helper.py`) kèm chế độ kiểm tra `--check`.
- [x] Siết chặt khóa đăng nhập toàn diện trước khi mở sách (`access_scope='authenticated'`, JWT trên API sách/PDF/tìm kiếm/hotspot/ảnh trích xuất & `AuthGateCard` trên giao diện).
- [x] Xây dựng Xưởng Sơ đồ Tư duy Tương tác (`MindMapStudio.tsx` + `UserMindMap` CRUD + thuật toán dựng & dàn trang tự động theo chương/từ khóa + xuất PNG/JSON).
- [x] Xây dựng Trợ lý AI Ôn thi Chuyên ngành (`AiExamCoachPanel.tsx` + `exam_engine.py`: Hỏi đáp Ôn thi dẫn trang, Luyện Vấn đáp Viva 4 tiêu chí, Đề Thi thử Bấm giờ — giữ nguyên cơ chế chặn giải hộ 44 câu hỏi gốc).
- [x] Nâng cấp toàn diện mô hình 3D WebGL Three.js (PBR CanvasTexture, máy móc tổ hợp có khớp nối, mặt cắt địa chất công trình & 2D SVG dự phòng) lên **45 mô hình quy trình chuyên biệt** phủ đủ các kỹ thuật thi công, kiểm tra QC và sự cố Chương 1–6 kèm tìm kiếm từ khóa & bộ tối ưu UX.
- [x] Xây dựng **Thư viện Máy móc, Thiết bị & Cấu kiện 3D (`/equipment`)** gồm **36 mô hình** có ảnh kết xuất studio Blender + bàn xoay tương tác WebGL/GLB 360°, phân tích bộ phận cấu tạo và hiển thị ảnh xem trước tại `LibraryPage` & `Factory3DPage`.
- [x] Kết xuất thực tế bằng Blender 4.5.17 LTS (`BLENDER_EEVEE_NEXT` + FFmpeg) đầy đủ **45/45 cảnh quy trình** (`ASSET_INVENTORY.json`) và **36/36 thiết bị 3D** (`storage/assets/*`).
- [x] Chạy đầy đủ kiểm thử cuối cùng (Pytest 14/14, Vitest 2/2, Vite Build exit 0, Playwright Desktop + Mobile E2E 17/17 PASS, `start_TLU_SmartBook.bat --check` PASS) và cập nhật `TEST_REPORT.md`, `BLENDER_PIPELINE.md`, `USER_GUIDE_VI.md`.
