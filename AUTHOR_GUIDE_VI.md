# HƯỚNG DẪN BIÊN TẬP GIÁO TRÌNH & HOTSPOT (`AUTHOR_GUIDE_VI.md`)

1. Truy cập **Author Studio** (`/studio`) bằng tài khoản có quyền `lecturer`, `author`, `editor` hoặc `system_admin`.
2. **Bước 1–2:** Điền thông tin giáo trình đa ngành tại *Tạo sách mới*, chọn lĩnh vực (`geotechnical_foundation`, `hydraulics`, `law`, `economics`, `it`, ...) rồi tải từng tệp `.docx` hoặc `.pdf`. Hệ thống tự động băm SHA-256 và lập chỉ mục mục lục/trang.
3. **Bước 3–5:** Mở tab **Biên tập Hotspot trực quan**, chọn trang PDF, nhấn giữ kéo chuột trực tiếp trên trang để vẽ khung hotspot chuẩn hóa `[0..1]`, gán loại học liệu và gắn tài nguyên từ *Thư viện dùng chung* (hoặc tái sử dụng tài nguyên đã có ở sách khác).
4. **Bước 6 (Không cần API AI):** Bấm *Xuất gói công việc Antigravity JSON* tại tab **Gói .smartbook.zip & Antigravity Offline**, xử lý ngoại tuyến bằng Antigravity rồi bấm *Nhập lại học liệu vào hàng đợi kiểm duyệt*.
5. **Bước 7–8:** Dùng trang **Đề nghị tác giả rà soát** đối chiếu các lỗi đánh máy/đánh số ở bản in gốc mà không sửa tài liệu gốc, chuyển trạng thái kiểm duyệt `pending_review → approved → published`, xuất gói `.smartbook.zip` để chuyển giao sang đơn vị khác.
