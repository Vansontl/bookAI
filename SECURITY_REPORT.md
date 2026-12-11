# SECURITY & COPYRIGHT REPORT (`SECURITY_REPORT.md`)

## 1. Bảo toàn Bản quyền & Dữ liệu Gốc
- Không đưa toàn bộ giáo trình vào repository công khai trừ khi được chủ sở hữu cho phép; các tệp `.docx` gốc lưu cục bộ trong `source_documents/` và `storage/originals/` cùng mã băm **SHA-256** để kiểm chứng bất biến.
- Giáo trình hỗ trợ thiết lập `access_scope` gồm `public` (khách xem công khai), `authenticated` (yêu cầu đăng nhập), và `course` (theo lớp học phần).
- API trợ lý AI kiểm tra quyền truy cập sách trước khi trả lời và không vượt qua cơ chế từ chối giải hộ câu hỏi ôn tập ngay cả khi bị prompt trực tiếp.

## 2. Xác thực, Phân quyền (RBAC) & Tách biệt Secret
- Xác thực JWT chữ ký HS256 và mật khẩu băm `bcrypt` phía máy chủ FastAPI. Không chứa `service_role` key hay `ai_api_key` trong mã nguồn frontend (`GET /api/v1/system/config` loại bỏ `ai_api_key` khỏi JSON trả về).
- Bảo vệ tuyến biên tập (`Author Studio`), `3D Factory`, `Teaching Studio` và `Admin Center` bằng decorator `require_roles(...)`.
- Migration PostgreSQL `migrations/001_initial_postgresql_rls.sql` cung cấp chính sách Row Level Security (RLS) sẵn sàng khi triển khai Supabase.

## 3. An toàn Thực thi & Phòng chống Lạm dụng
- **Calculation Plugin API (`calculations.py`):** Cấm tuyệt đối dùng `eval()` hay `exec()`. Mọi công thức được cài đặt tường minh kèm kiểm tra kiểu, NaN/Inf và biên vật lý.
- **Blender Render Worker (`worker.py`):** Chặn lệnh shell tùy ý từ trình duyệt; chỉ nhận SceneSpec đạt chuẩn JSON Schema, giải phóng đường dẫn `.resolve().is_relative_to(settings.jobs_path.resolve())`.
- Ghi nhật ký thay đổi học liệu và cấu hình vào bảng `audit_logs` và `content_reviews`.
