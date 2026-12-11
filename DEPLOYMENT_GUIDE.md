# HƯỚNG DẪN CÀI ĐẶT, VẬN HÀNH VÀ TRIỂN KHAI (`DEPLOYMENT_GUIDE.md`)

## 1. Yêu cầu Hệ thống
- Windows 10/11 (hoặc Linux server nếu triển khai online PDF đã chuyển đổi sẵn)
- Python 3.11+ & Node.js 20+
- **Blender 4.5 LTS** (thiết lập biến môi trường `BLENDER_EXECUTABLE` trong `.env`) & **FFmpeg** trong `PATH`
- (Tùy chọn production) PostgreSQL 15+ / Supabase + Object Storage (S3/MinIO)

## 2. Cấu hình Biến môi trường (`.env`)
Sao chép `.env.example` thành `.env` và cập nhật:
- `JWT_SECRET_KEY`: chuỗi bí mật ký JWT ít nhất 32 ký tự.
- `DATABASE_URL`: mặc định `sqlite:///./tlu_smartbook.db` cho chạy thử nhanh; dùng `postgresql+psycopg://...` khi lên production.
- `BLENDER_EXECUTABLE`: đường dẫn tới tệp `blender.exe` (không mã hóa cứng trong mã nguồn).
- **Tuyệt đối không đặt `service_role` key hay `ai_api_key` vào mã frontend (`apps/web`).**

## 3. Triển khai Thực tế (Production)
1. **Database:** Áp dụng tuần tự `migrations/001_initial_postgresql_rls.sql` và `migrations/002_v3_smart_learning.sql` lên PostgreSQL/Supabase để bật đầy đủ Row Level Security (RLS) và các bảng V3.0.
2. **Backend API:** Build frontend (`cd apps/web && npm ci && npm run build`) -> chạy FastAPI bằng `uvicorn services.api.app.main:app --host 0.0.0.0 --port 8000 --workers 2` (tự động serve API `/api/v1` và static SPA `apps/web/dist` + `storage/` qua Nginx reverse proxy hoặc Caddy HTTPS).
3. **Render Worker riêng:** Có thể tách `services/render_worker` sang máy trạm GPU NVIDIA để nhận job render `standard`/`high_quality` qua hàng đợi mà không ảnh hưởng API người đọc.
