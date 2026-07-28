# Supabase staging setup

`database/migrations/001_initial_schema.sql` là nguồn sự thật duy nhất của
database schema V0.1. Alembic hiện chỉ là scaffold và không được dùng song song
để tạo schema khác.

## 1. Tạo project và lấy connection string

1. Tạo một Supabase project riêng cho staging.
2. Chờ database ở trạng thái healthy, sau đó bấm **Connect**.
3. Chọn connection:
   - Direct connection: phù hợp migration/backup và backend dài hạn nếu môi
     trường có IPv6.
   - Supavisor session pooler, cổng 5432: phù hợp Render hoặc máy IPv4-only.
   - Transaction pooler, cổng 6543: dành cho serverless/short-lived traffic;
     không phải lựa chọn mặc định cho FastAPI service dài hạn.
4. Nếu password có ký tự đặc biệt, URL-encode phần password trước khi ghép URL.
5. Với SQLAlchemy/Psycopg, dùng dạng:

```text
postgresql+psycopg://<user>:<encoded-password>@<host>:<port>/postgres?sslmode=require
```

Supabase mô tả direct/session/transaction pooler và giới hạn IPv4 tại
[Connect to your database](https://supabase.com/docs/guides/database/connecting-to-postgres).

## 2. Migration, seed và smoke test

Trong PowerShell session:

```powershell
$env:DATABASE_URL = "<SUPABASE_DATABASE_URL>"
.\scripts\database.ps1 migrate
.\scripts\database.ps1 seed
.\scripts\database.ps1 check
.\scripts\database.ps1 smoke-test
```

Runner chỉ in trạng thái kết nối, không in connection string. Migration tạo
`postgis` và `pgcrypto`; không bật `vector` trong V0.1.

Kiểm tra thủ công bằng SQL Editor:

```sql
SELECT PostGIS_Version();
SELECT count(*) AS cafes FROM cafes;
SELECT code FROM vibe_tags ORDER BY code;
SELECT
  name,
  ST_Y(location::geometry) AS latitude,
  ST_X(location::geometry) AS longitude
FROM cafes
ORDER BY name;
```

Supabase cũng cho phép quản lý extension trong Dashboard; xem
[Postgres extensions](https://supabase.com/docs/guides/database/extensions).

## 3. Chạy backend bằng PostgreSQL

```powershell
$env:DATA_SOURCE = "postgres"
$env:DATABASE_URL = "<SUPABASE_DATABASE_URL>"
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Xác minh:

```text
GET http://localhost:8000/health
GET http://localhost:8000/api/v1/cafes
GET http://localhost:8000/api/v1/cafes/goc-nho-uit
```

Chạy integration tests:

```powershell
$env:TEST_DATABASE_URL = $env:DATABASE_URL
.\.venv\Scripts\python.exe -m pytest -m integration
```

## 4. Reset staging database

Chỉ dùng cho project staging không có dữ liệu cần giữ. Sao lưu trước, rồi chạy
trong Supabase SQL Editor:

```sql
DROP TABLE IF EXISTS
  reports,
  favorites,
  reviews,
  cafe_vibe_scores,
  vibe_tags,
  cafe_amenities,
  amenities,
  opening_hours,
  cafe_social_links,
  cafe_images,
  cafes,
  users
CASCADE;
```

Sau đó chạy lại `migrate`, `seed`, `check`, `smoke-test`. Không drop toàn bộ
`public` schema vì Supabase có grants và dịch vụ phụ thuộc schema đó.

## 5. RLS và Auth

Backend V0.1 kết nối bằng PostgreSQL connection string và chưa dùng Supabase
Auth/Data API. Không thêm policy RLS giả tạo ở phase này. Thiết kế Auth/RLS,
roles và write access thuộc Phase 2.
# Phase 2

Sau migration 001, chạy migration 002 bằng database runner để tạo migration
tracking/checksum và admin audit fields. Không tạo admin bằng SQL seed; dùng
`backend/scripts/create_admin.py` với password prompt ẩn.
