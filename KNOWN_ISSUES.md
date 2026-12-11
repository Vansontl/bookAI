# CÁC VẤN ĐỀ TỒN ĐỌNG VÀ HẠN CHẾ ĐÃ GHI NHẬN (`KNOWN_ISSUES.md`)

> Tài liệu ghi nhận trung thực các giới hạn kỹ thuật hiện tại của hệ thống TLU SmartBook Studio V3.0 mà không che giấu hoặc tự động gắn nhãn hoàn tất giả.

## 1. Tài nguyên Đồ họa Blender & Video
- **44 mô hình nền còn giữ độ phân giải hình `960×540` (nhưng đã bổ sung đủ thoại tiếng Việt):** Toàn bộ **`46/46` tệp `.mp4`** trên hệ thống (`44` video mô phỏng quy trình + `ch4_coc_khoan_nhoi.mp4` + `ch4_coc_khoan_nhoi_lecture.mp4`) hiện đã được tổng hợp giọng thuyết minh Piper tiếng Việt `aac` đồng bộ từng giai đoạn và phụ đề `.vtt`/`.srt`. Tuy nhiên `44` cảnh ngoài Chương 4 Mục 4.2 vẫn giữ độ phân giải hình `960×540 @ 24 fps` (`quality_tier: "preview"`, `review_status: "pending_review"` trong `SIMULATION_MANIFESTS.json`), còn cảnh chủ lực Ch.4 Mục 4.2 đã ở mức Full HD `1920×1080 @ 24 fps` PBR + Avatar PiP.
- **Tốc độ kết xuất Blender & MuseTalk trên GPU đơn (RTX A3000 6GB):** Render 1 cảnh Full HD `180` khung hình mất `143.39s` và tổng hợp `78.5s` MuseTalk PiP mất `166.65s`. Vì vậy không thể dùng MuseTalk Full Lecture realtime trên máy có 1 GPU; hệ thống giải quyết bằng **Pre-rendered Cache** cho bài giảng dài và **Viseme Bank + Piper Phoneme Alignments** cho tương tác tức thì.

## 2. Chuyên môn Giáo trình & Dữ liệu Bổ trợ
- **Nội dung bổ sung chờ hội đồng chuyên môn duyệt (`expert_verified: false`):** Các hotspot diễn giải AI, phần lớn mô hình 3D trong `simulations`, và các bài giảng `SmartLesson` tự nạp vẫn cần giảng viên bộ môn Địa kỹ thuật / Công nghệ xử lý nền móng rà soát trước khi coi là học liệu thẩm định chính thức ở mức đại trà.
- **Một số lỗi đánh máy hoặc ký hiệu trong giáo trình Word/PDF gốc:** Bảo toàn nguyên văn tuyệt đối theo Nguyên tắc Bảo toàn Giáo trình; mọi điểm nghi ngờ chỉ lưu vào danh sách đề nghị tác giả rà soát (`CONTENT_REVIEW.md`), không tự sửa nguồn.
- **Dữ liệu PLAXIS / Cảm biến IoT Chương 6 & Tình huống Hố móng Chương 5:** Tiếp tục ghi nhãn rõ là **dữ liệu mô phỏng giáo dục**, không thay thế kết quả phần mềm phần tử hữu hạn hay thiết kế ngoài thực địa.

## 3. Nhận diện Giọng nói Trực tiếp (STT) & Đóng gói Frontend
- **Web Speech API (`vi-VN`):** Tính năng hỏi đáp bằng micro trình duyệt phụ thuộc vào hỗ trợ Web Speech API của Chrome/Edge và kết nối dịch vụ nhận dạng giọng nói của trình duyệt; nếu không khả dụng, hệ thống tự thông báo và cho phép nhập câu hỏi văn bản trực tiếp (`ReaderTutorPanel.tsx`).
- **Kích thước gói JavaScript (`apps/web/dist`):** Các chunk thư viện `vendor_three` (~`1,065 kB`) và `vendor_charts` (~`1,036 kB`) vượt mức cảnh báo `500 kB` của Vite và nên tiếp tục tách bằng `React.lazy()` ở đợt tối ưu tiếp theo.
