# Kiến trúc GuCafe Finder

## Luồng triển khai mục tiêu

```text
Vercel: React/Vite frontend
          ↓ HTTPS / JSON
Render: FastAPI, 1 Uvicorn worker
          ↓ SQLAlchemy + Psycopg
Supabase: PostgreSQL + PostGIS
```

Frontend giữ interaction, filter V0.1 và MapLibre. Backend là ranh giới dữ liệu,
validation và error contract. Repository interface giúp chạy local bằng JSON
trong khi API không cần biết nguồn dữ liệu.

## Backend

```text
Route → CafeService → CafeRepository
                         ├─ MockCafeRepository
                         └─ PostgresCafeRepository
```

`DATA_SOURCE=mock` đọc `app/data/cafes.sample.json` một lần và cache repository
read-only giữa các request. Chỉ khi chọn `postgres`, backend mới yêu cầu
`DATABASE_URL`, do đó thiếu Supabase không làm mock mode crash.

## Vì sao không chạy model AI trên Render Free

V0.1 không cần model để tìm và lọc theo các tag cố định. Model ML/NLP làm tăng
RAM, cold start và thời gian build, không phù hợp tài nguyên miễn phí. Phase 4
chỉ thêm natural-language search sau khi đã có dữ liệu đo được; inference nên
dùng dịch vụ tách biệt hoặc thuật toán nhẹ, không nhúng dependency AI nặng vào
web service.

## Ranh giới V0.1

PostgreSQL repository đã có truy vấn đọc cho list/detail và hydrate dữ liệu từ
các bảng quan hệ, nhưng chưa phải đường chạy mặc định. Authentication, admin,
review, favorite và ranking được giữ ngoài runtime cho đến đúng phase.

Repository dùng một SQL query có aggregate/subquery theo cafe, không chạy query
riêng cho từng item. Runtime pool được giới hạn `2 + 1 overflow`, bật pre-ping
và recycle để phù hợp Render Free/Supabase staging.
# Phase 2 admin flow

```text
Lazy React admin route
  → Bearer JWT
  → FastAPI require_admin
  → PostgreSQL user/role lookup
  → PostgresAdminRepository
  → PostGIS schema + audit log
```

Public mock/PostgreSQL repository flow vẫn giữ nguyên. Admin data luôn dùng
PostgreSQL; không có default admin/password trong mock mode.
