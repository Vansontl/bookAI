# AGENTS & MODULE COORDINATION (`AGENTS.md`)

Tài liệu phân định vai trò kiến trúc cho các module tự động trong **TLU SmartBook Studio** (Phát triển bởi **PentaMind**, hướng dẫn bởi **TS. Nguyễn Văn Sơn, PGS.TS. Đồng Kim Hạnh**):

1. **Document Processing Agent (`services/document_processor`)**: Trích xuất cấu trúc `.docx`/`.pdf` không sửa nguồn, xuất ánh xạ trang in vs PDF, phát hiện bất thường gửi vào `author_review_flags`.
2. **Knowledge & Pedagogy Agent (`services/knowledge_engine`)**: Tạo chỉ mục tìm kiếm tiếng Việt có dấu/không dấu, vận hành chế độ `offline_curated` hoặc LLM connector tùy chọn, thực thi luật gợi ý 3 cấp (cấm trả lời trọn vẹn bài tập ôn tập).
3. **3D Factory Producer Agent (`blender/`, `services/render_worker`)**: Xác thực `SceneSpec` và `Storyboard` theo JSON Schema, sinh hình học tham số qua Blender 4.5+ LTS Python API (`bpy`) và xuất tài nguyên web `.glb`/`.mp4`/`.vtt`.
4. **Verification & QA (`tests/`)**: Độc lập kiểm tra toàn vẹn dữ liệu, RBAC, bộ tính kỹ thuật và kiểm thử trình duyệt thật bằng Playwright.
