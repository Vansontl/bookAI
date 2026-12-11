# PLUGIN DEVELOPMENT GUIDE (`PLUGIN_DEVELOPMENT_GUIDE.md`)

Hệ thống **TLU SmartBook Studio** được thiết kế mở để bổ sung bộ tính Virtual Lab và bộ sinh 3D Blender cho các ngành học khác mà không cần sửa Core Platform:

## 1. Thêm Bộ tính Kỹ thuật / Kinh tế / Thủy lợi (Calculation Plugin API)
Mở `services/api/app/calculations.py` (hoặc đăng ký module mới vào từ điển `CALCULATION_MODULES`):
- Định nghĩa `ParameterSpec` gồm `symbol`, `label_vi`, `unit`, `default`, `min_val`, `max_val`.
- Viết hàm thuần Python `compute_fn(cleaned_params)` (tuyệt đối không dùng `eval()`).
- Bổ sung ít nhất 1 bộ `worked_tests` với đầu vào và kết quả kỳ vọng độc lập.
- Kiểm chứng bằng `GET /api/v1/lab/calculations/verify`.

## 2. Thêm Bộ sinh 3D Blender cho Ngành mới
- Bổ sung module Python mới vào `blender/asset_generators/` nhận tham số và kiểm tra miền hợp lệ.
- Đăng ký ánh xạ tên generator trong `blender/pipeline/build_scene.py` và tạo `SceneSpec` + `Storyboard` mới tuân thủ `packages/schemas/scene_spec.schema.json`.
- Tái sử dụng Asset Library qua `/api/v1/factory/assets`.
