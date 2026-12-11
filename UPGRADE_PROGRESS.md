# BÁO CÁO TIẾN ĐỘ NÂNG CẤP TLU SMARTBOOK STUDIO V3.1 (`UPGRADE_PROGRESS.md`)

Tài liệu đối chiếu trung thực mức độ khắc phục 7 hạng mục tồn tại sau kiểm toán độc lập lần 2 (từ commit `16d56b4f38de17d626555a17bd5586c8e7aafb03` trên nhánh `upgrade/v3-smart-learning`).

## 1. Bảng Thống kê Số lượng Video & Mô hình Blender Thực tế (`BLENDER_QUALITY_MATRIX.xlsx`)

| Hạng mục thống kê | Số lượng đo thực tế | Trạng thái trung thực |
| :--- | :---: | :--- |
| Tổng số nhóm mô phỏng Blender | **45** | Bao phủ đủ 6 chương giáo trình + 1 biến thể Lecture PiP (`46` MP4 trên đĩa). |
| Video ở mức `Quick Preview 960×540` | **38** | Giữ trung thực nhãn `preview` / `pending_review`, không khai khống là Full HD. |
| Video `Full HD 1920×1080 @ 24fps` gốc | **7** (+ **1** bản Lecture Avatar PiP = **8 MP4 HD**) | `ch4_coc_khoan_nhoi` (`360` frame gốc, `210.6s`) + 6 mô phỏng đại diện Ch.1, Ch.2 (2), Ch.3, Ch.5, Ch.6 (`96` frame gốc/cảnh, `31.75s–35.17s`). |
| Mô phỏng đã dựng lại / nâng cấp hình học & animation trong V3.1 | **7** | Sửa triệt để lỗi dư vỉa đệm cát `ch2_the_nen_lop_dem` & va chạm xe lu; nâng cấp flagship Ch.4 lên 9 giai đoạn dài `210.6s`; dựng mới 6 cảnh HD. |
| Video có lời giảng tiếng Việt Piper TTS (`AAC`) | **46 / 46** (`45/45` cơ bản + `1` lecture) | Kiểm chứng qua `ffprobe` (`test_all_videos_on_disk_have_voice_audio_and_vtt`). |
| Video có phụ đề `.vtt` | **45 / 45** mô phỏng (+ `ch4_coc_khoan_nhoi_lecture.vtt`) | Trình phát web tải phụ đề đồng bộ tùy chọn bật/tắt. |
| Video ghép sẵn Avatar Minh Anh PiP (MuseTalk CUDA) | **1** (`ch4_coc_khoan_nhoi_lecture.mp4`) | `5,265` khung hình Avatar CUDA thật (`12.71 fps`), lệch thời lượng A/V `29.56 ms`. Các bài khác dùng Live Viseme Bank trên WebGL. |
| Đã thẩm định chuyên môn | **1** (`ch4_coc_khoan_nhoi`) | Đã rà soát hình học, địa tầng, quy trình 9 bước và contact sheet 16 khung hình. |
| Chưa thẩm định (chờ GV bộ môn) | **44** | Sẵn sàng giao diện & 46 contact sheet tại `storage/previews/contact_sheets/` để giảng viên rà soát. |

## 2. Trạng thái Từng Hạng mục Yêu cầu Nâng cấp V3.1

1. **Nâng cấp chất lượng mô phỏng Blender:**
   - Đã nâng cấp bài giảng flagship Chương 4 `ch4_coc_khoan_nhoi.mp4` từ `78.5s` (`180` frame) lên **`210.625s` (~3,5 phút)** với **`360` khung hình `1920×1080` PBR gốc** và bản `ch4_coc_khoan_nhoi_lecture.mp4` **`210.542s`** ghép Avatar Minh Anh MuseTalk PiP.
   - Đã sửa hình học đệm cát (`geotech_generators.py`: thu gọn `top_w=6.72 < 6.8` nằm lọt hố đào, chỉnh vị trí xe lu `roller.location.x = -1.4` trong `build_scene.py`) cho `ch2_the_nen_lop_dem` và kết xuất mới **6 video Full HD 1080p** trải đều Ch.1, Ch.2, Ch.3, Ch.5, Ch.6 (`render_v31_hd_batch.py`, `build_v31_chapter_hd_videos.py`).
   - **Điểm tồn tại ghi nhận trung thực:** `38/45` mô phỏng còn lại vẫn ở độ phân giải `960×540 Quick Preview` (đều đã có thoại Piper và phụ đề `.vtt`), chờ đợt render Full HD 1080p bổ sung khi triển khai thực tế; ở một số góc quay xa của `ch2_bac_tham_gia_tai`, `ch3_khoan_phut_man_chong_tham`, `ch6_bim_4d_digital_twin` và `ch3_tuong_hao_bentonite`, đỉnh cần trục/giá khoan nằm sát mép khung hình trên.
2. **Kiểm tra chất lượng hình ảnh thực tế:** Đã tạo `46` contact sheet `4×4` (`16` khung hình/video) tại `storage/previews/contact_sheets/`, kiểm tra trực quan 11 sheet đại diện + montage `docs/v31_evidence/blender_v31_hd_montage.jpg`, lập bảng đánh giá chi tiết từng công nghệ trong [`BLENDER_QUALITY_MATRIX.xlsx`](file:///D:/AI_nenmong/TLU-SmartBook-Studio/BLENDER_QUALITY_MATRIX.xlsx).
3. **Nhân vật Minh Anh & Đồng bộ môi:** Bổ sung bộ lọc ngưỡng RMS trong `services/avatar_runtime/tts_adapter.py` (`TIMELINE_VERSION = 4`), dừng tức thì trạng thái nói trên `AvatarController.ts`, thêm nút chọn cỡ **`S | M | L`**, thu gọn, ẩn và khôi phục trong `AvatarPanel.tsx` & `SmartClassroomPlayer.tsx`.
4. **Mở rộng Smart Classroom:** Nâng từ `7` lên **`18` bài học** trải đều 6 chương (`Ch.1: 3`, `Ch.2: 4`, `Ch.3: 3`, `Ch.4: 3`, `Ch.5: 3`, `Ch.6: 2`), gắn đúng số trang PDF, trích đoạn nguyên văn `book_excerpt`, hình minh họa `linked_figure`, nút chuyển `Mô hình 3D` / `Video 3D Thuyết minh`, và kiểm chứng đồng bộ timeline thực tế trong Playwright (`184 → 188 → 192 → 195`).
5. **Tối ưu giao diện & Code Splitting:** Giảm lượng JS tải trang chủ từ `1,125 KB` xuống còn **`233 KB`** (`index` + `vendor_react`), giảm `vendor_charts` từ `1,036.32 kB` xuống **`501.60 kB`**, tách `React.lazy()` 11 route, khắc phục tràn ngang trên `/lab` để đạt Zero Horizontal Overflow trên Desktop, iPhone (`390×844`), Android (`412×915`) và Tablet (`768×1024`).
6. **Khắc phục triệt để Bảo mật:** Hoàn thiện RBAC theo đơn vị & lớp học phần (`auth.py`), khóa state machine hotspot (`hotspots.py`), phân quyền từng tài nguyên & mô phỏng (`lab.py`), dựng tầng kiểm soát `/storage/*` zero-trust hỗ trợ streaming HTTP `206` (`media_guard.py`), cô lập lưu trữ phiên bản theo `book_id/version_id/content_hash` + rollback (`studio.py`), và vượt qua `pytest tests/api/test_security_v31_remediation.py`.
7. **Kiểm thử & Bàn giao:** Hoàn tất 5 video minh chứng E2E cục bộ, ảnh minh chứng UI/Blender tại `docs/v31_evidence/`, và đầy đủ 6 báo cáo V3.1 chuẩn bị đẩy lên nhánh `upgrade/v3-smart-learning`.
