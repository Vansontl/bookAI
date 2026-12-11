# HƯỚNG DẪN SỬ DỤNG & KHỞI CHẠY — TLU SMARTBOOK STUDIO (TIẾNG VIỆT)

## 1. Khởi chạy Nhanh trên Windows (`.bat`)
- **Chế độ sử dụng thực tế (1 nhấp chuột):** Nháy đúp tệp `start_TLU_SmartBook.bat` ở thư mục gốc `TLU-SmartBook-Studio\`. Kịch bản tự kiểm tra `.venv`, build sẵn bản frontend nếu chưa có `apps/web/dist`, tự tìm cổng trống (`8000`, `8001`...), khởi chạy Backend + Frontend và mở trình duyệt mặc định. Có thể chạy tham số `--check` từ terminal để kiểm tra trạng thái server (`HTTP 200`).
- **Chế độ lập trình viên (Hot Reload):** Chạy `start_dev.bat` để bật song song FastAPI (port `8000`) và Vite dev server (`5173`).

## 2. Đăng nhập & Bảo vệ Học liệu
- Giáo trình được thiết lập chế độ **yêu cầu đăng nhập trước khi mở sách (`authenticated`)**: người dùng chưa đăng nhập chỉ xem được thông tin kệ sách có biểu tượng khóa, không thể đọc nội dung PDF, ảnh hình vẽ trích xuất hoặc hotspot.
- Khi bấm **Đăng nhập / Đăng ký tài khoản** hoặc vào trực tiếp đường dẫn đọc sách, màn hình khóa cung cấp form đăng nhập/đăng ký (hỗ trợ Mã sinh viên). Quản trị viên khởi tạo tài khoản ban đầu qua `scripts/seed_foundation_book.py` (cấu hình mật khẩu bằng biến môi trường `SEED_ADMIN_PASSWORD`, `SEED_LECTURER_PASSWORD`, `SEED_REVIEWER_PASSWORD`, `SEED_STUDENT_PASSWORD` hoặc tự sinh ngẫu nhiên khi khởi tạo).

## 3. Dành cho Sinh viên
1. **Thư viện Giáo trình Số (`/`):** Giao diện Trang chủ tinh gọn tập trung vào phần giới thiệu, nút truy cập nhanh và kệ **Thư viện Giáo trình Số** dạng kệ sách 3D hoặc danh sách (lọc/tìm theo tên, tác giả, học phần, ngành đào tạo); nhấn `Ctrl+K` bất kỳ lúc nào để mở bảng Tìm nhanh nhảy tới chương, công thức hoặc mô phỏng.
2. **Đọc sách 3D (`/books/<id>/read`):**
   - Dùng phím mũi tên, nút *Trang trước/Trang sau*, kéo góc phải trang hoặc vuốt cảm ứng để lật trang; có thể đổi tông giấy đọc (*Giấy sáng / Giấy vàng êm mắt / Ban đêm*).
   - Kích vào **khoảng trống trên trang sách** để chuyển sang chế độ đọc phóng to vector 50%–400% sắc nét.
   - Kích trực tiếp vào **Hình ảnh / Sơ đồ minh họa trên trang sách** (viền nét đứt kèm nhãn `3D ↻ Xoay`, phủ đủ toàn bộ 96 hình trong sách) hoặc thẻ hình ở bảng bên phải để bật **mô hình 3D đúng bản chất hình trên nền trong suốt** (nhìn xuyên thấu trang sách phía sau — phân biệt chính xác từ rây hạt đất Hình 1.2, đầm nén Proctor Hình 2.1, vòi phun 3 pha Jet Grouting Hình 2.36, cọc tre/tràm Hình 2.27, cừ Larsen Hình 5.4 đến lưới FEM PLAXIS Hình 6.9): kéo chuột trái để xoay 360°, cuộn chuột để phóng to/thu nhỏ, chuyển góc camera (*Góc 3/4, Chính diện, Nhìn từ trên, Mặt cắt bên*), bật tắt *Thiết bị / Cấu kiện* ↔ *Toàn cảnh Địa tầng*, xem đối chiếu *Ảnh gốc* PiP hoặc *Khung lưới*.
   - Kích vào các **Hotspot màu** khác trên trang để xem giải thích thuật ngữ, công thức hoặc mở mô phỏng 3D. Có thể tắt toàn bộ hotspot để đọc y hệt bản in.
   - Nhấn nút **Nghe đọc sách / Nghe đọc trang** trên thanh công cụ (hoặc bôi đen đoạn văn ở chế độ phóng to rồi chọn **Đọc đoạn này**) để bật trình phát giọng đọc tiếng Việt (`Giọng nữ Hoài My` / `Giọng nam Nam Minh`), điều chỉnh tốc độ `0.85x–1.5x`, tự động chuyển trang đọc liên tục, bật bảng **Lời đọc** đồng bộ từng câu hoặc tải tệp `.mp3` học ngoại tuyến (hệ thống tự dự phòng giọng đọc trình duyệt khi ngoại tuyến).
   - Mở tab **Trợ lý AI** bên phải để hỏi giải thích khái niệm theo đúng ngữ cảnh trang đang đọc.
3. **Phòng Thí nghiệm & Mô phỏng 3D (`/lab`) và Thư viện Máy móc 3D (`/equipment`):**
   - Khám phá đủ **45 mô phỏng quy trình 3D WebGL bám sát từng bước thi công, kiểm tra chất lượng & xử lý sự cố từ Chương 1 đến Chương 6** (cùng ô tìm kiếm từ khóa nhanh & lọc theo chương), mô phỏng tự động chuyển động liên tục, đầy đủ vật liệu PBR, máy móc tổ hợp chân thực, xoay 360°, phóng to/thu nhỏ, kéo **mặt cắt địa chất X/Y/Z**, điều chỉnh timeline từng bước thi công, chuyển đổi xem file **Blender `.GLB`**, hoặc bật chế độ *So sánh 2 mô hình* / *Chế độ 2D mặt cắt*.
   - Xem **Video 3D Blender (Lặp liên tục 24 fps, chọn tốc độ `0.5x`/`1x`/`1.5x`)** hoặc chuyển sang tab **Video Thực tế YouTube** ngay dưới khung 3D để đối chiếu video thi công/nguyên lý thực tế từ các kênh kỹ thuật nền móng uy tín (BAUER, Keller, Menard, PLAXIS, Michels, Sunward...).
   - Truy cập **Máy móc 3D (`/equipment`)** để quan sát trực quan ảnh kết xuất studio Blender 4.5 và mô hình `.GLB` xoay 360° tiếp đất chuẩn xác của **36 máy móc, thiết bị & cấu kiện thi công nền móng** kèm cấu tạo bộ phận và liên kết mở nhanh quy trình thi công tương ứng.
   - Thử nghiệm bộ **Công thức Cấp 2** (kiểm tra đơn vị & chạy kiểm thử độc lập) và thực hành **Bài tập tình huống Chương 5** (cảnh báo dữ kiện khảo sát thiếu).
4. **Trung tâm Ôn thi AI & Sơ đồ Tư duy (`/learning`):**
   - **Câu hỏi cuối chương gốc (44 câu):** Mở lần lượt **3 cấp gợi ý Socratic** (từ chỉ dẫn trang đến dàn ý lập luận — tuyệt đối không lộ đáp án hoàn chỉnh), soạn câu trả lời tự luận và đính kèm sơ đồ vẽ tay để lưu/nhận phản hồi.
   - **Trợ lý AI Hỏi đáp & Ôn thi:** Gồm 3 phân hệ *(1) Hỏi đáp Ôn thi* bám sát giáo trình có liên kết mở đúng trang PDF, *(2) Luyện Vấn đáp (Viva)* chấm điểm phản hồi 4 tiêu chí kèm câu hỏi xoáy tiếp theo, và *(3) Đề Thi thử Bấm giờ* tự sinh câu hỏi trắc nghiệm / đúng sai / điền khuyết từ nội dung sách.
   - **Xưởng Sơ đồ tư duy:** Cho phép xem sơ đồ 6 chương, **tự động dựng sơ đồ theo chương hoặc từ khóa**, chuyển đổi bố cục *Tỏa nhánh* / *Cây ngang*, kéo thả sắp xếp lại vị trí nút, thêm/sửa/xóa nhánh ghi chú, **lưu sơ đồ cá nhân** lên tài khoản và xuất ảnh **PNG** hoặc **JSON**.
   - **Tự kiểm tra tương tác & Thẻ Thuật ngữ:** Bài tập ghép cặp, sắp xếp quy trình thi công, nhận diện khuyết tật/sự cố và thẻ ghi nhớ Flashcard song ngữ Việt–Anh.

## 4. Dành cho Giảng viên & Quản trị viên (`/teaching`, `/studio`, `/factory`, `/admin`)
- **Trình chiếu lớp học (`/teaching`):** Toàn màn hình máy chiếu, bút vẽ bảng trực tiếp, soạn Lesson Plan, xuất `.pptx` / `.docx` / `.pdf` và tạo mã **QR** dẫn tới đúng trang sách.
- **3D Factory (`/factory`):** Kiểm tra môi trường `Doctor`, chạy & theo dõi Render Job Blender 4.5.17 LTS thật theo 4 profile (`draft`, `mobile`, `standard`, `high_quality`) và tải trực tiếp `.glb` / `.mp4` / `.vtt`.
- **Author Studio (`/studio`) & Admin Center (`/admin`):** Nhập mới Word/PDF, kéo vẽ chỉnh sửa hotspot trực quan, kiểm duyệt quy trình 4 trạng thái, cấu hình thương hiệu/chế độ AI động, đổi `access_scope` giáo trình (`public`/`authenticated`/`course`), xem audit log và xuất Excel `.xlsx` rà soát chuyên gia.
