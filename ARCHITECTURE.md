# ARCHITECTURE — TLU SMARTBOOK STUDIO

## 1. Kiến trúc Đa giáo trình (Universal Multi-Textbook Model)
Hệ thống tách rời hoàn toàn **Core Platform** khỏi **Content Packs**:
`Đơn vị đào tạo → Khoa/Viện → Bộ môn → Học phần → Giáo trình → Phiên bản bất biến → Chương → Mục → Trang → Học liệu / Hotspot`.
Mỗi đối tượng liên kết qua khóa ngoại UUID (`SQLAlchemy` ORM trên SQLite mặc định và migration `migrations/001_initial_postgresql_rls.sql` cho PostgreSQL + Supabase RLS).

## 2. Nguyên tắc Bảo toàn Tài liệu Gốc (Source Preservation Layer)
- Tệp nguồn `.docx` gốc lưu nguyên vẹn tại `storage/originals/` và `source_documents/`, kèm SHA-256 trong bảng `source_files`.
- Văn bản hiển thị qua `PDF.js` sử dụng bản PDF chuyển đổi nguyên trạng từ Microsoft Word COM (`WINWORD.EXE`) không sửa chữ, công thức hay đánh số gốc.
- Lớp tương tác (`hotspots`, `resources`, `glossary_terms`, `practice_questions`, `author_review_flags`) nằm ở lớp dữ liệu độc lập, bật/tắt tùy ý.

## 3. Phân lớp Hệ thống
- **Frontend (`apps/web`)**: React 18 + TypeScript + Vite + Tailwind CSS + React Router + `pdfjs-dist` + `@react-three/fiber` + `@react-three/drei` + `echarts` + `dexie` (IndexedDB offline) + PWA Service Worker (`/sw.js`).
- **Backend API (`services/api`)**: FastAPI + Pydantic v2 + SQLAlchemy + JWT (`PyJWT` / `passlib` bcrypt) + JSON Schema validation (`jsonschema`) + exporters (`python-pptx`, `python-docx`, `openpyxl`, `qrcode`, `pymupdf`).
- **Knowledge & Calculation Engines (`services/knowledge_engine`, `services/api/app/calculations.py`)**: Tìm kiếm có dấu/không dấu tiếng Việt, AI context assistant (offline curated + optional Ollama/OpenAI/Gemini), Calculation Plugin API kiểm tra đơn vị & miền giá trị nghiêm ngặt.
- **3D Factory (`blender/` + `services/render_worker`)**: Blender 4.5.17 LTS chạy chế độ nền qua subprocess giới hạn trong thư mục dự án, đọc `job_manifest.json`, sinh hình học tham số trong `blender/asset_generators/geotech_generators.py`, xuất `.blend`, `.glb`, PNG sequence, `.mp4` H.264, `.webp`, `.vtt`/`.srt` và `narration.txt`.
