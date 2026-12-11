# HƯỚNG DẪN CÀI ĐẶT & TRIỂN KHAI PHIÊN BẢN V3.0 (`DEPLOYMENT_GUIDE_V3.md`)

## 1. Yêu cầu Phần mềm & Phần cứng
- **Hệ điều hành máy chủ / máy biên soạn 3D & Avatar:** Windows 11 (đã kiểm chứng trên NVIDIA RTX A3000 Laptop GPU `6144 MiB` VRAM, CUDA), hoặc Linux server cho dịch vụ Web/API phục vụ video và viseme đã render sẵn.
- **Công cụ bắt buộc cho phát triển & vận hành đầy đủ:**
  - Python `3.12+` (`.venv`) với `piper-tts==1.9.0`, `onnx`, `fastapi`, `sqlalchemy`, `pymupdf`, `openpyxl`, `playwright`.
  - Node.js `20+` (`npm`) để build `apps/web`.
  - **Blender `4.5.17 LTS`** (cấu hình biến `BLENDER_EXECUTABLE` trong `.env`).
  - **FFmpeg / FFprobe** (`>= 7.x`/`9.x` có trong `PATH`).
  - Mô hình giọng nói offline Piper đặt tại `storage/voices/piper/vi_VN-vais1000-medium/vi_VN-vais1000-medium.onnx` (và `.onnx.json`).
- **Thành phần tùy chọn cho Render MuseTalk CUDA trực tiếp:**
  - Môi trường Python riêng của **MuseTalk 1.5** (mặc định tự tìm tại `C:\TLUAI_V7_RUNTIME`, tách biệt hoàn toàn với `.venv` của FastAPI để tránh xung đột PyTorch/CUDA). Khi chạy trên máy không có GPU rời, hệ thống tự động chuyển sang chế độ **Viseme Bank + Piper Offline** mà không bị sập API.

## 2. Cấu hình Biến Môi trường (`.env`)
Tham khảo `.env.example`, tạo `.env` ở thư mục gốc (tuyệt đối **không commit `.env`** lên Git):
- `JWT_SECRET_KEY`: chuỗi bí mật ít nhất 32 ký tự.
- `DATABASE_URL`: mặc định `sqlite:///./tlu_smartbook.db` cho chạy thử cục bộ; dùng `postgresql+psycopg://...` khi triển khai máy chủ/Supabase.
- `BLENDER_EXECUTABLE`: đường dẫn tuyệt đối tới `blender.exe`.
- `AI_MODE`: mặc định `offline_curated` (chạy 100% chức năng cốt lõi không cần khóa API trả phí).
- `CORS_ALLOW_ORIGINS`: danh sách origin hợp lệ trên production.

## 3. Quy trình Khởi tạo Dữ liệu & Migration V3.0
1. **Cài đặt phụ thuộc:**
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   cd apps\web ; npm ci ; npm run build ; cd ..\..
   ```
2. **Migration PostgreSQL (nếu dùng Postgres/Supabase):** Chạy lần lượt [`001_initial_postgresql_rls.sql`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/migrations/001_initial_postgresql_rls.sql) và [`002_v3_smart_learning.sql`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/migrations/002_v3_smart_learning.sql). Với SQLite cục bộ, hàm `init_db()` tự tạo đủ 22 bảng V3 mới và bổ sung các cột còn thiếu an toàn.
3. **Nạp/đồng bộ dữ liệu bài giảng & Avatar:** Khởi động FastAPI sẽ tự gọi `ensure_default_avatar_seeded()` và `ensure_default_lessons_and_manifests()`.
4. **Kiểm tra hệ thống & Chạy thử:**
   ```powershell
   .\.venv\Scripts\python.exe scripts\doctor.py
   .\.venv\Scripts\uvicorn.exe services.api.app.main:app --host 127.0.0.1 --port 8000
   ```
   (Hoặc dùng `start_TLU_SmartBook.bat` trên Windows.)
