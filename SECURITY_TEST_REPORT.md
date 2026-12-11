# BÁO CÁO KIỂM THỬ BẢO MẬT & PHÂN QUYỀN V3.0 (`SECURITY_TEST_REPORT.md`)

## 1. Kiểm soát Truy cập Theo Vai trò (RBAC Backend Enforcement)
Mọi tuyến biên tập, sản xuất 3D, giảng dạy và quản trị đều áp đặt decorator `require_roles(...)` phía máy chủ FastAPI chứ không chỉ ẩn nút tại giao diện:
- **Xưởng 3D (`factory.py`):** `/api/v1/factory/scenes`, `/api/v1/factory/jobs` trả HTTP `401` đối với khách chưa đăng nhập và HTTP `403` đối với tài khoản sinh viên; chỉ cho phép `system_admin` và các vai trò biên tập/sản xuất (`EDITOR_ROLES`).
- **Xưởng Giảng dạy (`teaching.py`) & Lớp học Thông minh (`classroom.py`):** Tạo/cập nhật/duyệt bài giảng, render segment avatar trả `401` / `403` khi token không thuộc giảng viên hoặc quản trị viên.
- **Tuyến Avatar Runtime (`avatar.py`):**
  - `/api/v1/avatar/tts/{filename}` có kiểm tra chặn path-traversal trước khi phục vụ tệp `.wav`.
  - Truy vấn nội dung sách để phát âm (`ensure_book_access`) kiểm tra `access_scope` của sách (chặn khách mở sách `authenticated`/`restricted`).
  - Phân quyền upload video trạng thái Flow, xem thống kê GPU nội bộ hoặc xóa cache thuộc nhóm `system_admin` / biên tập viên.
- **Quản trị Hệ thống (`admin.py`):** Gán vai trò chuẩn `system_admin`, `lecturer`, `student`... và API tạo/liệt kê sao lưu SQLite (`POST /api/v1/admin/backup`, `GET /api/v1/admin/backups`) yêu cầu quyền quản trị tuyệt đối.

## 2. Cô lập Bản nháp & Tính Bất biến của Bản Xuất bản
- **`test_draft_hotspots_hidden_from_students_and_published_immutable` (`tests/api/test_security_v3.py`):**
  - Tạo 1 hotspot nháp (`pending_review`) gắn với trang 2: tài khoản `student` gọi `/api/v1/hotspots?include_drafts=true` và `/api/v1/books/{id}/pages/2?include_draft_hotspots=true` đều **không nhận được** bản nháp này; tài khoản quản trị mới xem được bản nháp để duyệt.
  - Phiên bản sách đã xuất bản (`published`) từ chối thao tác nạp đè tài liệu mới với mã **HTTP `409 Conflict`**, bảo vệ toàn vẹn dữ liệu lịch sử của sinh viên.

## 3. Bảo mật Môi trường, Bí mật & Zero External Token Leaks
- Không chứa `.env`, JWT secret, mật khẩu thử nghiệm, cookie hay token của tài khoản ngoài trong mã nguồn Git.
- Tài nguyên nhân vật TLU kế thừa từ `D:\TLU_AI_KIOSK_V2_0` được sao chép có chọn lọc chỉ gồm ảnh/video công khai không nhạy cảm; bỏ qua toàn bộ tệp `.env` và thông tin phiên của hệ thống ngoài.
- Bộ lọc tính toán (`calculations.py`) vẫn giữ nguyên kiểm tra biên và cấm `eval()`/`exec()`; chế độ mặc định `AI_MODE=offline_curated` không truyền khóa API lên trình duyệt (`GET /api/v1/system/config` ẩn trường khóa bí mật).

## 4. Bằng chứng Thực thi Thực tế
- **Pytest (`tests/api/test_security_v3.py` + `test_api_core.py` + `test_avatar_v3.py` + `test_classroom_v3.py`):** Được xác thực cả `401` (khách), `403` (sinh viên), `409` (bản xuất bản bất biến) và `200`/`201` (quản trị/giảng viên).
- **E2E API Boundary Check (`tests/e2e/test_e2e_v3_comprehensive.py`):** Token sinh viên bị chặn HTTP `403` trên `/factory/jobs` (`POST`), `/admin/users` (`GET`), và `/teaching/lessons` (`POST`).
