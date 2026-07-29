# GuCafe Finder

GuCafe Finder giúp tìm quán cà phê theo vị trí và “gu quán”. Bản V0.2 chạy
local bằng dữ liệu mock hoặc PostgreSQL/PostGIS và đã hoàn tất code Data & Admin
System; production cloud vẫn chờ credentials và public deployment.

## Tính năng V0.2

- Tìm quán theo tên hoặc địa chỉ; lọc nhiều gu và giá tối đa.
- Sắp xếp theo rating, xóa bộ lọc và xử lý trạng thái loading/error/empty.
- Bản đồ MapLibre + OpenStreetMap, marker/popup, focus quán và định vị trình duyệt.
- Danh sách responsive, ảnh fallback nội bộ và trang chi tiết `/cafes/:slug`.
- FastAPI API với health, danh sách, query filters và chi tiết.
- Hai data source: `mock` mặc định và `postgres` scaffold.
- 12 quán mẫu mô phỏng tại Thủ Đức.
- Database runner, PostgreSQL integration tests và production smoke scripts.
- Test, lint, format check, typecheck, dependency audit, production build và CI.
- Admin Bearer JWT với Argon2, role lấy từ PostgreSQL và trang đăng nhập riêng.
- Admin CRUD quán, ảnh URL, social links, giờ mở cửa, tiện ích và điểm gu.
- Import JSON có dry-run/giới hạn record; migration tracking có checksum.
- Batch ingestion local từ Overture Maps + OpenStreetMap, chuẩn hóa/classify/
  deduplicate và xuất CSV candidate UTF-8 BOM để review thủ công.

## Công nghệ

Frontend: React, Vite, TypeScript, React Router, TanStack Query, MapLibre GL JS,
Tailwind CSS, ESLint, Vitest.

Backend: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Psycopg 3, Alembic,
Uvicorn, Pytest, Ruff.

Database: PostgreSQL, PostGIS; pgvector dự kiến ở phase sau.

## Kiến trúc

```text
React/Vite (Vercel)
        ↓ HTTP/JSON
FastAPI (Render, 1 Uvicorn worker)
        ↓ repository
Mock JSON hoặc Supabase PostgreSQL/PostGIS
```

Backend tuân theo `Route → Service → Repository`. Xem thêm
[docs/architecture.md](docs/architecture.md).

## Cấu trúc

```text
frontend/    React application
backend/     FastAPI application
database/    PostgreSQL/PostGIS migration và seed
ingestion/   Batch job open-POI độc lập, không ghi production database
data/        Cache/output local; crawl artifacts không commit
docs/        Kiến trúc, API, deployment, roadmap và sơ đồ
scripts/     Script dev và quality gate cho Windows/Unix
```

## Chạy nhanh

Yêu cầu: Node.js 22+, npm, Python 3.12+.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd ..\frontend
npm install
cd ..
.\scripts\dev.ps1
```

Mở `http://localhost:5173`. API docs ở `http://localhost:8000/docs`.

## Chạy frontend

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

`VITE_API_BASE_URL` mặc định là `http://localhost:8000/api/v1`.

## Chạy backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Mock JSON là chế độ mặc định nên không cần PostgreSQL.

## Docker

```bash
docker compose up --build
```

Compose chạy PostGIS và backend tại `http://localhost:8000`. Backend vẫn dùng
mock để onboarding không phụ thuộc database; sau khi container PostGIS đã chạy
migration/seed, có thể đổi `DATA_SOURCE=postgres` để dùng repository SQL.
Credential `postgres/postgres` trong Compose chỉ dành cho development local,
không phải cấu hình production và không được expose database ra Internet.

## Database staging

`database/migrations/001_initial_schema.sql` và
`002_admin_system.sql` là nguồn sự thật của schema V0.2.

```powershell
$env:DATABASE_URL = "<POSTGRESQL_URL>"
.\scripts\database.ps1 migrate
.\scripts\database.ps1 seed
.\scripts\database.ps1 check
.\scripts\database.ps1 smoke-test
```

Integration tests tự skip khi thiếu `TEST_DATABASE_URL`:

```powershell
$env:TEST_DATABASE_URL = $env:DATABASE_URL
cd backend
.\.venv\Scripts\python.exe -m pytest -m integration
```

## Test và quality gates

```powershell
.\scripts\check.ps1
```

Hoặc chạy riêng:

```powershell
cd frontend
npm run lint
npm run typecheck
npm test -- --run
npm run build
npm audit --omit=dev

cd ..\backend
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pytest
```

## Biến môi trường

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Base URL frontend |
| `APP_NAME` | `gucafe-api` | Tên service |
| `APP_VERSION` | `0.2.0` | Phiên bản API |
| `APP_ENV` | `development` | Môi trường |
| `DEBUG` | `false` | FastAPI debug |
| `DATA_SOURCE` | `mock` | `mock` hoặc `postgres` |
| `DATABASE_URL` | trống | SQLAlchemy Psycopg URL |
| `CORS_ORIGINS` | `http://localhost:5173` | Origin cách nhau bằng dấu phẩy |
| `LOG_LEVEL` | `INFO` | Mức log |
| `JWT_SECRET` | trống | Secret ký JWT; bắt buộc ở production |
| `JWT_ALGORITHM` | `HS256` | Thuật toán JWT được cho phép |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Thời hạn access token |
| `ADMIN_IMPORT_MAX_RECORDS` | `500` | Giới hạn record mỗi import |

Không commit `.env` hoặc secret.

## Crawl open-POI candidate

Pipeline chỉ dùng Overture Maps Places và OpenStreetMap/Overpass, không gọi
Google Maps/Google Places và không tự publish vào bảng `cafes`.

```powershell
.\backend\.venv\Scripts\python.exe -m venv .venv-ingestion
.\.venv-ingestion\Scripts\python.exe -m pip install -r ingestion\requirements.txt
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli crawl-hcm `
  --output data\exports\hcm_cafe_candidates.csv
```

Xem [ingestion README](ingestion/README.md),
[thiết kế ingestion](docs/data-ingestion-design.md) và
[hướng dẫn review CSV](docs/csv-review-guide.md). Output là candidate chưa xác
minh và được giữ local, không commit mặc định.

## API endpoints

| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/health` | Render health check |
| GET | `/api/v1/health` | Versioned health |
| GET | `/api/v1/cafes` | Danh sách và filter |
| GET | `/api/v1/cafes/{slug}` | Chi tiết quán |
| POST | `/api/v1/auth/admin/login` | Đăng nhập admin |
| GET | `/api/v1/auth/admin/me` | Admin hiện tại |
| GET/POST | `/api/v1/admin/cafes` | Danh sách/tạo quán |
| GET/PUT/PATCH/DELETE | `/api/v1/admin/cafes/{id}` | Xem/sửa/ẩn quán |

Chi tiết public API: [docs/api.md](docs/api.md). Admin API:
[docs/admin-api.md](docs/admin-api.md).

## Tạo tài khoản admin

Sau khi migrate database, đặt `DATABASE_URL` và chạy:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts/create_admin.py `
  --email admin@example.com `
  --name "GuCafe Admin"
```

Script hỏi password hai lần bằng prompt ẩn, không nhận password qua tham số và
không tạo password mặc định. Mở `/admin/login` để đăng nhập.

## Deploy

- Vercel: chọn thư mục `frontend`, build `npm run build`, output `dist`, đặt
  `VITE_API_BASE_URL`.
- Render: dùng `backend/render.yaml`, health path `/health`, một Uvicorn worker,
  root directory `backend`, `DATA_SOURCE=postgres`, nhập `DATABASE_URL` và
  `CORS_ORIGINS` qua Dashboard.
- Supabase: chạy migration rồi seed trong `database/`, cấu hình `DATABASE_URL`
  khi chuyển sang PostgreSQL.

Xem [deployment](docs/deployment.md), [Supabase setup](docs/supabase-setup.md),
[environment variables](docs/environment-variables.md) và
[production acceptance](docs/production-acceptance.md). Kết quả chạy deployment
mới nhất: [production deployment report](docs/production-deployment-report.md).

## Trạng thái và roadmap

V0.2 hoàn thành code Phase 2 Data & Admin System. Review/favorite, ranking AI và
natural-language search chưa triển khai. Trạng thái production hiện tại là
`READY_FOR_MANUAL_DEPLOYMENT`: Supabase, Render, Vercel và visual smoke chưa
chạy vì môi trường không có credentials/public URL. Roadmap:
[docs/phases.md](docs/phases.md).
