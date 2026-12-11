# BÁO CÁO KHẮC PHỤC TRIỆT ĐỂ BẢO MẬT V3.1 (`SECURITY_REMEDIATION_REPORT.md`)

Tài liệu mô tả chi tiết các lỗ hổng kiểm toán đã xử lý triệt để tại tầng Backend (`services/api/app/`) và kết quả kiểm thử đối chứng chéo trên từng đơn vị, lớp học phần, tài nguyên và phiên bản giáo trình.

---

## 1. Tổng hợp Các Điểm Sửa lỗi Bảo mật Đã Triển khai

### 1.1 `auth.py` — Phân quyền Theo Đơn vị / Giáo trình & Fail-Closed
- Thêm `get_user_role_assignments()`, `has_system_admin_scope()`, `has_scoped_book_role()`, `require_book_editor()`:
  - Loại bỏ cơ chế bỏ qua kiểm tra toàn cục đối với `lecturer`, `author`, `reviewer`, `editor`, `department_head`. Chỉ duy nhất `system_admin` (hoặc `admin`) gắn phạm vi hệ thống (`scope_type == 'system'`) mới có quyền xuyên đơn vị.
  - Mọi tài khoản biên tập/kiểm duyệt chỉ thao tác được với giáo trình thuộc đúng `academic_unit` / `department` / `book` trong `RoleAssignment`, hoặc học phần giảng dạy (`classroom`), hoặc do chính mình tạo. Vai trò `student` tuyệt đối không được tính là editor kể cả khi có bản ghi đơn vị.
- Nâng cấp `ensure_book_access()`:
  - Bắt buộc **fail-closed (`403 Forbidden`)** khi thiếu `db` hoặc `book_obj` ở chế độ truy cập có điều kiện.
  - Với sách `access_scope == "course"`, bắt buộc xác minh người học thuộc `ClassMember` của lớp học gắn học phần (`CourseBook`) hoặc là `Classroom.lecturer_id` / editor đúng phạm vi đơn vị.
- Vá **11 lời gọi thiếu ngữ cảnh `(db, book_obj)`** tại `learning.py` và `books.py`, đồng thời siết kiểm tra phạm vi đơn vị/lớp tại `classroom.py`, `teaching.py`, `admin.py`, `factory.py`.

### 1.2 `hotspots.py` & State Machine Kiểm duyệt
- Loại bỏ hoàn toàn trường `status` khỏi schema `HotspotUpdate` và kích hoạt `ConfigDict(extra="forbid")` -> gửi `{"status": "published"}` qua `PATCH /api/v1/hotspots/{id}` bị FastAPI từ chối ngay với mã **`422`**.
- Mọi chuyển trạng thái hotspot / resource / book version bắt buộc đi qua `POST /api/v1/studio/reviews/transition` với đồ thị `ALLOWED_REVIEW_TRANSITIONS` (`draft -> pending_review -> approved -> published`); hành vi nhảy cóc `draft -> published` bị chặn với mã **`409 Conflict`**.

### 1.3 `lab.py` & API Tài nguyên (`GET /resources`, `GET /resources/{id}`)
- Siết `list_simulations`, `get_simulation`, `list_resources` và bổ sung `GET /api/v1/resources/{resource_id}`: lọc theo cả trạng thái (`published`/`approved`) và quyền truy cập thực tế của từng sách liên kết (`book_id`, `ResourceLink`) + `access_scope`.
- Không trả tài nguyên `draft` hoặc thuộc sách `course`/`restricted` cho người dùng ngoài lớp hoặc khách vãng lai (`401`/`403`), kể cả khi truyền tham số `include_unpublished=True`.

### 1.4 `media_guard.py` & `main.py` — Bảo vệ `/storage/*` Zero-Trust Hỗ trợ Range `206`
- Tích hợp `storage_access_guard_middleware` chặn trước `StaticFiles` (giữ nguyên khả năng truyền `HTTP 206 Partial Content` khi tua video MP4):
  - **Cấm tuyệt đối (`403`)** truy cập trực tiếp qua `/storage/*` đối với `originals`, `pdf`, `packages`, `exports`, `audio`, `voices` và chống path traversal (`..`).
  - `/storage/images/*`: chỉ miễn đăng nhập cho tiền tố công khai (`cover*`, `tlu_logo*`, `logo*`); ảnh nội dung giáo trình kiểm tra token + quyền đọc đúng giáo trình.
  - `/storage/avatar_cache/*`: kiểm tra chủ sở hữu phiên cá nhân (`owner_user_id`) hoặc quyền đọc sách liên quan; trả `401`/`403` với người ngoài.
  - `/storage/models/*`, `/storage/videos/*`, `/storage/previews/*`, `/storage/figure_models/*`: đối chiếu ngược về bảng `Simulation`, `LessonSegment`, `Resource`, `Book` và áp dụng `_authorize_simulation` / `_authorize_resource_rows` thay vì phục vụ công khai toàn bộ. Chỉ mục `AssetLibraryItem` & tài nguyên đã phân loại `access_scope='public'` mới mở công khai.
- Frontend cập nhật `withMediaToken()` (`apps/web/src/lib/api.ts`) gắn token truy cập hợp lệ khi phát video/audio/GLB bảo vệ.

### 1.5 `studio.py` & `database.py` — Lưu trữ Phiên bản Bất biến & Rollback
- Thêm các cột (`003_v31_security_and_quality.sql`, `_apply_sqlite_column_migrations()`): `parent_version_id`, `rollback_from_version_id`, `storage_dir`, `source_bundle_sha256` trên `book_versions`; `book_id`, `access_scope` trên `resources`; `access_scope` trên `simulations`.
- Quy chuẩn đường dẫn lưu trữ theo **`storage/originals/{book_id}/{version_id}/{sha[:12]}_{filename}`** và **`storage/pdf/{book_id}/{version_id}/`**, không ghi đè tệp nguồn các phiên bản trước.
- Bổ sung API `GET /api/v1/studio/books/{book_id}/versions` và `POST /api/v1/studio/books/{book_id}/versions/{version_id}/rollback` cho phép khôi phục phiên bản cũ mà vẫn giữ nguyên vẹn tệp nguồn/PDF của mọi phiên bản.

---

## 2. Kết quả Bộ Kiểm thử Đối chứng Chéo (`tests/api/test_security_v31_remediation.py`)

Cả 2 hàm kiểm thử chuyên sâu đều **PASSED** (nằm trong tổng `29 passed` của `pytest tests\ -v`):

| Tình huống kiểm thử bảo mật | Kết quả quan sát được |
| :--- | :--- |
| `ensure_book_access("course", student, db=None, book_obj=None)` | Ném `HTTPException(403)` fail-closed (PASSED). |
| Giảng viên Đơn vị A (`KCT`) tạo sách / nạp PDF / sửa hotspot / sửa quyền sách thuộc Đơn vị B | Tất cả đều bị chặn `403` (PASSED). |
| Sinh viên Lớp A mở sách/mô phỏng/tài nguyên `access_scope='course'` của Lớp B (và ngược lại) | Khách -> `401`, sai lớp -> `403`, đúng lớp -> `200`; danh sách `/resources` và `/lab/simulations` ẩn hoàn toàn bản ghi chưa duyệt & sai lớp (PASSED). |
| `PATCH /hotspots/{id}` gửi `{"status": "published"}` | Từ chối `422` (`extra="forbid"`) (PASSED). |
| Chuyển trạng thái nhảy cóc `draft -> published` | Từ chối `409`; tuần tự `draft -> pending_review -> approved -> published` -> `200` (PASSED). |
| Truy cập `/storage/{originals,pdf}/*`, `/storage/{videos,models,figure_models,avatar_cache}/*` không token / sai lớp | Chặn `401`/`403`; đúng lớp + header `Range: bytes=0-15` trả **`206`** với đúng 16 byte (PASSED). |
| Nạp PDF `v1.0` -> `v2.0` -> Rollback về `v1.0` | Đường dẫn `approved_pdf_path` tách biệt, SHA-256 khác nhau, rollback về `v1.0` giữ cả tệp PDF `v1.0` và `v2.0` nguyên vẹn trên đĩa (PASSED). |
