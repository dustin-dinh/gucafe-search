# Thiết kế database

Nguồn thiết kế: `docs/diagrams/gucafe-erd.puml`. Migration chuẩn là
`database/migrations/001_initial_schema.sql`.

| Bảng | Vai trò | Quan hệ chính |
|---|---|---|
| `users` | Người dùng và admin | Tạo cafe, review, favorite, report |
| `cafes` | Thông tin quán và PostGIS location | Trung tâm các quan hệ |
| `cafe_images` | Ảnh URL bên ngoài | Nhiều ảnh thuộc một cafe |
| `cafe_social_links` | Link social chính thức | Unique theo cafe/platform |
| `opening_hours` | Giờ mở theo ngày 0–6 | Unique theo cafe/ngày |
| `amenities` | Danh mục tiện ích | Many-to-many qua `cafe_amenities` |
| `cafe_amenities` | Tiện ích tại quán | Composite primary key |
| `vibe_tags` | Danh mục gu | Code unique |
| `cafe_vibe_scores` | Điểm gu 0–1 | Cafe + vibe composite key |
| `reviews` | Đánh giá 1–5 | Một review/user/cafe |
| `favorites` | Quán yêu thích | User + cafe composite key |
| `reports` | Báo sai thông tin | Có người xử lý tùy chọn |

`cafes.location` là `GEOGRAPHY(POINT, 4326)` và có GIST index. API chuyển điểm
thành `latitude`/`longitude` để client dễ sử dụng. Foreign key dùng cascade cho
dữ liệu phụ thuộc hoàn toàn vào cafe; danh mục dùng restrict để tránh xóa nhầm.
Seed V0.1 có thể chạy lại nhờ upsert và thay lại chính xác các relationship của
12 cafe mẫu. Integration test đối chiếu slug, tọa độ, giá, rating, vibe,
amenities, social links và opening hours giữa JSON mock với PostgreSQL.

`database/migrations/001_initial_schema.sql` là nguồn sự thật của schema.
`scripts/database.ps1` dùng chính file này cho migration, không duy trì một
schema Alembic thứ hai. Sample seed dùng UUID deterministic để liên kết 12 cafe,
images, 7 ngày mở cửa, social links, amenities và vibe scores.
# Migration 002

`002_admin_system.sql` thêm `users.is_active`, `users.last_login_at`,
`cafes.updated_by`, status `hidden`, source vibe `admin`, `admin_audit_log`,
trigger `updated_at` và `schema_migrations`. Runner lưu SHA-256 và từ chối chạy
nếu checksum migration đã áp dụng bị thay đổi.
