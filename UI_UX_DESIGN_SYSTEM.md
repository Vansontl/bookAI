# HỆ THỐNG THIẾT KẾ UI/UX — TLU SMARTBOOK STUDIO V3.0 (`UI_UX_DESIGN_SYSTEM.md`)

## 1. Triết lý & Định hướng Thẩm mỹ
- Tập trung tối đa vào nội dung học tập và không gian đọc sách, giảm nhiễu nút bấm kỹ thuật trên màn hình sinh viên.
- Bảo toàn nhận diện Trường Đại học Thủy lợi (TLU) bằng logo chính thức (`/tlu_logo.png`), màu xanh học thuật và đỏ nhấn vừa phải, ưu tiên chế độ **Light** mặc định cho đọc giáo trình dài và hỗ trợ chuyển sang chế độ **Dark** (`[data-theme="dark"]`).
- Hỗ trợ hoàn chỉnh trên Desktop (`1440×900`), Tablet và Mobile (`390×844` kèm thanh điều hướng đáy cố định và `BottomSheet`).

## 2. Design Tokens (`apps/web/src/styles/tokens.css`)
Tất cả trang và component dùng chung bộ CSS variables nhập trước `@tailwind base;` trong `apps/web/src/index.css`:

| Nhóm Token | Giá trị Light (`:root`) | Giá trị Dark (`[data-theme="dark"]`) | Công dụng |
|---|---|---|---|
| `--tlu-primary` | `#0b4f8a` | `#0b4f8a` | Nút hành động chính, viền active, tiêu đề TLU |
| `--tlu-secondary` | `#1565a8` | `#1565a8` | Nút phụ, thanh phân đoạn |
| `--tlu-accent` | `#0284c7` | `#0284c7` | Liên kết nổi bật |
| `--tlu-red` | `#b71c1c` | `#b71c1c` | Điểm nhấn TLU, nút `danger`, tạm dừng khẩn cấp |
| `--tlu-bg` | `#f8fafc` | `#0f172a` | Nền trang chính |
| `--tlu-surface` | `#ffffff` | `#1e293b` | Nền thẻ (`Card`), thanh công cụ, dialog |
| `--tlu-surface-muted` | `#f1f5f9` | `#334155` | Nền tab chưa chọn, thanh phụ |
| `--tlu-text` / `--tlu-text-muted` | `#0f172a` / `#475569` | `#f1f5f9` / `#94a3b8` | Chữ chính và chú thích |
| `--tlu-border` | `#e2e8f0` | `#334155` | Đường viền mảnh `1px` |
| `--tlu-success` / `--tlu-warning` / `--tlu-error` | `#15803d` / `#b45309` / `#b91c1c` | `#4ade80` / `#fbbf24` / `#f87171` | Trạng thái kiểm duyệt, cảnh báo an toàn |
| `--tlu-font-sans` | `"Be Vietnam Pro", system-ui, ...` | (kế thừa) | Font tiếng Việt đầy đủ dấu, sắc nét |
| `--tlu-radius-{sm,md,lg}` | `0.5rem` / `0.75rem` / `1rem` | (kế thừa) | Bo góc thống nhất |

## 3. Thư viện Component Dùng chung (`apps/web/src/components/ui/`)
Xuất tập trung từ `apps/web/src/components/ui/index.ts`:
- **`Primitives.tsx`**: `Button` (`primary`, `secondary`, `outline`, `ghost`, `danger`; cỡ `sm`/`md`/`lg`), `IconButton`, `Card`, `Tabs`, `Dropdown`, `SearchBox`, `Tooltip`, `Progress`, `EmptyState`, `LoadingState`, `ErrorState`.
- **`Overlays.tsx`**: `Dialog` (`role="dialog"`, `aria-modal="true"`), `Drawer` (trái/phải), `BottomSheet` (cho mobile viewport < 1024px).
- **`DomainCards.tsx`**: `BookCard` (gọi `Book3DCoverCard`), `ResourceCard` (hiển thị nhãn AI nếu `is_ai_generated`), `SimulationCard`, `MediaPlayer` (MP4 + `.vtt`), `LearningTimeline`.
- **`AvatarPanel.tsx`**: Thành phần hiển thị TLU AI Tutor với 6 chế độ bố cục (`sidebar`, `floating_pip`, `collapsed`, `fullscreen`, `audio_only`, `hidden`) và double-buffer HTMLVideoElement + Canvas Viseme.

## 4. Phân tách Menu & Không gian theo Vai trò (`Navbar.tsx`)
- **Không gian Sinh viên (`STUDENT_NAV`):** `Đọc giáo trình`, `Học cùng AI`, `Khám phá 3D`, `Luyện tập`, `Sổ tay của tôi`. Tài khoản & lịch sử trong menu cá nhân; không hiển thị Author Studio, 3D Factory hay Admin Center trong thanh điều hướng sinh viên.
- **Không gian Giảng viên (`LECTURER_NAV`):** `Giáo trình`, `Biên soạn học liệu`, `Bài giảng thông minh`, `Nhân vật AI`, `Xưởng 3D`.
- **Không gian Quản trị viên (`ADMIN_NAV`):** `Tổng quan`, `Người dùng & Quyền`, `Giáo trình & Kiểm duyệt`, `Render Jobs`, `Cấu hình Avatar AI`, `Hệ thống & Sao lưu`.
- Mọi tuyến quản trị và biên soạn đều bị khóa ở cả UI và Backend RBAC (`401`/`403`).
