# BÁO CÁO ĐÁNH GIÁ UI/UX V2 → V3 (`UI_UX_AUDIT_REPORT.md`)

> Đối chiếu trực tiếp bằng kiểm tra ảnh chụp màn hình thực tế trên trình duyệt Edge/Chromium tại **Desktop (`1440×900`)** và **Mobile (`390×844`)** trước (`backups/pre_v3/`) và sau nâng cấp V3.0 (`test-results/e2e_v3_shots/`).

## 1. Các Vấn đề UI/UX đã Được Khắc phục từ V2 sang V3
1. **Trang chủ sinh viên rườm rà thông số kỹ thuật -> Đã tinh giản:**
   - Gỡ các thẻ thống kê kỹ thuật (`GLB`, `Render Job`, `Hotspot`) khỏi trang chủ sinh viên (`v3_library_guest.png`, `v3_library_student.png`); đặt thẳng tiến độ đọc, nút *Đọc tiếp*, *Học cùng AI*, *Lớp học 3D*, *Khám phá mô hình 3D*, *Ôn tập* và thẻ giới thiệu Trợ giảng Minh Anh (không tự động phát âm thanh).
2. **Trình đọc sách quá tải nút bấm & thiếu chế độ chuyên biệt -> Hợp nhất 4 Chế độ Đọc (`ReaderPage.tsx`):**
   - Thanh công cụ chia gọn theo 4 chế độ rõ ràng (`Sách 3D`, `Tập trung`, `Nghe đọc`, `Học cùng AI`); đẩy các chức năng ít dùng (`Đóng bìa`, `Phát Audio MP3 cổ điển`, `Sơ đồ tư duy`, `Ôn thi`) vào menu `...`.
3. **Chưa tách menu theo vai trò -> Đã phân tách rõ ràng (`Navbar.tsx`):**
   - Menu mặc định sinh viên chỉ gồm 5 nhóm học tập; toàn bộ công cụ biên soạn/sản xuất (`Biên soạn học liệu`, `Bài giảng thông minh`, `Nhân vật AI`, `Xưởng 3D`) và quản trị nằm ở chế độ làm việc Giảng viên/Quản trị viên và menu cá nhân.
4. **Hành vi đáp ứng Mobile (`390×844`) -> Đã sửa và kiểm tra 0px tràn ngang:**
   - Chuyển hai thanh bên Trình đọc sách thành `BottomSheet` trượt từ dưới (`lg+` dùng cột cố định), rút gọn nhãn thanh điều hướng đáy di động (`Đọc sách`, `Học AI`, `3D Lab`, `Ôn tập`, `Sổ tay`), thêm `whitespace-nowrap` cho nút `Đăng nhập`, bổ sung `AuthGateCard` khi khách truy cập `/classroom`, và sửa tràn ngang phần `<select>` ở `/classroom` từ `481px` xuống **`390px` (`0px` tràn ngang)**.

## 2. Danh sách Ảnh chụp Minh chứng V3 Đã Kiểm tra Trực quan
- Desktop `1440×900`: `v3_library_guest.png`, `v3_library_student.png`, `v3_reader_3d.png`, `v3_reader_focus.png`, `v3_reader_listen_tutor.png`, `v3_reader_tutor_qa.png`, `v3_classroom_ch4.png`, `v3_virtual_lab_ch4.png`, `v3_learning_viva.png`, `v3_avatar_studio.png`, `v3_teaching_studio.png`, `v3_author_studio.png`, `v3_admin_center.png`.
- Mobile `390×844`: `v3_mobile_home.png`, `v3_mobile_classroom.png`, `v3_mobile_reader.png`.
- Video quay thao tác thực tế E2E: `test-results/e2e_v3_shots/v3_demo_walkthrough.mp4` (`1280×720`, H.264, `66.72s`, `2,412,745 B`).
