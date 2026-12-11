# IMPLEMENTATION PLAN — TLU SMARTBOOK STUDIO v2.0

| Giai đoạn | Phạm vi công việc | Trạng thái |
|---|---|---|
| Giai đoạn 0 | Khởi tạo kiến trúc, kiểm tra môi trường (`doctor.py`), cài Blender 4.5.17 LTS & FFmpeg, bảo toàn SHA-256 tài liệu nguồn | Hoàn tất |
| Giai đoạn 1 | Chuyển đổi 6 chương `.docx` sang PDF (296 trang) qua Microsoft Word COM, kiểm kê `CONTENT_INVENTORY.json` & `CONTENT_REVIEW.md` (367 mục, 96 hình, 59 bảng, 59 công thức, 44 câu hỏi, 20+3 đề nghị rà soát) | Hoàn tất |
| Giai đoạn 2 | Kiến trúc đa giáo trình SQLite/PostgreSQL+RLS, 11 bộ tính toán kiểm chứng không `eval()`, REST API `/api/v1` cho 8 phân hệ, nạp đầy đủ giáo trình Công nghệ xử lý nền móng | Hoàn tất |
| Giai đoạn 3 | Xây dựng đầy đủ ứng dụng Web React + TypeScript (`Library`, `BookDetail`, `Reader 3D` với zoom vector 50–400% & Hotspot `[0..1]`, `Virtual Lab 3D` với cắt lớp X/Y/Z, `Learning Hub` 44 câu hỏi + gợi ý 3 cấp + sơ đồ tư duy, `Author Studio`, `3D Factory`, `Teaching Studio`, `Admin Center`) | Hoàn tất |
| Giai đoạn 4 | Blender 4.5.17 LTS Python `bpy` Automation (`build_scene.py`, 10+ bộ sinh tham số địa kỹ thuật, SceneSpec/Storyboard Schema, kết xuất `.blend`/`.glb`/`.mp4`/`.vtt`) | Hoàn tất |
| Giai đoạn 5 | Thử nghiệm mở rộng đa giáo trình (nhập giáo trình thứ 2 *Hướng dẫn An toàn & Pháp luật Thi công*, chia sẻ học liệu chéo không sửa core) + Kiểm thử Pytest/Vitest/Playwright E2E + Báo cáo nghiệm thu | Hoàn tất |
