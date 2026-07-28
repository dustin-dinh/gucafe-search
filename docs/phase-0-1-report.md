# Báo cáo cuối Phase 0–1 — GuCafe Finder

Ngày kiểm tra: 2026-07-28.

> Đây là báo cáo nghiệm thu Phase 0–1. Kết quả audit hiện tại và số lượng test
> mới nhất nằm tại `docs/pre-deployment-audit.md`.

## Status

`READY_FOR_MANUAL_DEPLOYMENT`

Code, local PostgreSQL, Docker và scripts đã nghiệm thu. Chưa thể deploy hoặc
visual-test Chrome vì môi trường không có Supabase/Render/Vercel credentials,
không có CLI tương ứng, không có browser session và thư mục chưa phải Git
repository.

## Baseline trước chỉnh sửa

| Gate | Kết quả |
|---|---|
| Frontend lint | PASS |
| Frontend typecheck | PASS |
| Frontend tests | PASS — 5/5 |
| Frontend build | PASS |
| Backend Ruff | PASS |
| Backend tests | PASS — 7/7 |
| npm audit `--omit=dev` | PASS — 0 vulnerability |
| `scripts/check.ps1` | PASS |

Baseline bundle có một JavaScript chunk 1.393,46 kB.

## Final quality gates

| Gate | Kết quả cuối |
|---|---|
| Frontend lint | PASS |
| Frontend typecheck | PASS |
| Frontend tests | PASS — 6/6 |
| Frontend build | PASS — MapLibre chunk tách riêng |
| Backend Ruff | PASS |
| Backend default suite | PASS — 17 pass, 8 integration skip |
| PostgreSQL integration suite | PASS — 8/8 |
| npm audit `--omit=dev` | PASS — 0 vulnerability |
| `scripts/check.ps1` | PASS |
| Docker Compose config | PASS |
| Docker build | PASS |

## Database

Đã chạy thật trên container `postgis/postgis:16-3.4` local:

- Migration: PASS.
- Seed: PASS và chạy lại an toàn cho sample relationships.
- PostGIS: PASS — `PostGIS 3.4`.
- Required tables: PASS — 12/12.
- Cafes: PASS — 12.
- Required vibes: PASS — 4.
- Mỗi cafe có image, opening hours, ít nhất 2 amenities và vibe score: PASS.
- Coordinate bounds, distance query và orphan checks: PASS.
- PostgreSQL repository/API integration tests: PASS — 7/7.
- FastAPI PostgreSQL mode: PASS; health báo `data_source=postgres`.
- OR vibe semantics, search, price, pagination, detail và 404: PASS.

Nguồn sự thật schema:
`database/migrations/001_initial_schema.sql`. Database runner:

```powershell
.\scripts\database.ps1 check
.\scripts\database.ps1 migrate
.\scripts\database.ps1 seed
.\scripts\database.ps1 smoke-test
```

## Frontend và MapLibre

- MapLibre được lazy-load thành chunk riêng.
- Initial JavaScript giảm từ khoảng 1.393 kB xuống khoảng 330 kB.
- Map chunk khoảng 1.056 kB; cảnh báo chunk lớn còn tồn tại nhưng không bị che.
- Unit tests mock WebGL đúng phạm vi jsdom.
- Visual Chrome desktop/mobile, marker/popup/card focus/geolocation: chưa chạy.
- Checklist thủ công: `docs/manual-visual-test.md`.

## Docker

- `docker build -t gucafe-api:phase-0-1 ./backend`: PASS.
- Production image chỉ cài `requirements-prod.txt`.
- Container mock mode: `/health` PASS, cafe count 12.
- Container PostgreSQL mode: `/health` PASS, API filter PASS.
- Một Uvicorn worker, non-root user, bind `0.0.0.0`, đọc `$PORT`: verified từ
  Dockerfile và runtime smoke.

## Deployment

| Target | Kết quả |
|---|---|
| Supabase staging | Chưa deploy — thiếu project/connection string |
| Render staging | Chưa deploy — thiếu account/token và Git repository |
| Vercel staging | Chưa deploy — thiếu account/token và Git repository |
| Production CORS | Chưa kiểm tra production |
| Production smoke | Chưa chạy với public URL |

`scripts/smoke-production.ps1` đã PASS khi chạy với local frontend và
PostgreSQL-backed API, gồm health, list, vibe filter, detail, SPA direct route
và CORS preflight.

## Security và configuration

- Không có `.env`, database URL, password, token hoặc service-role key trong
  repository.
- Frontend chỉ có `VITE_API_BASE_URL`; không thêm Supabase key.
- Render secrets dùng `sync: false`.
- Startup log chỉ ghi app version, environment và data source.
- SQLAlchemy pool: `pool_size=2`, `max_overflow=1`, pre-ping và recycle 300s.

## File chính đã thêm hoặc cập nhật

- `backend/scripts/manage_database.py`
- `backend/tests/integration/test_postgres_cafes.py`
- `backend/requirements-prod.txt`
- `backend/app/repositories/postgres_cafe_repository.py`
- `database/migrations/001_initial_schema.sql`
- `database/seeds/cafes.sample.sql`
- `scripts/database.ps1`, `scripts/database.sh`
- `scripts/smoke-production.ps1`, `scripts/smoke-production.sh`
- `docs/supabase-setup.md`
- `docs/environment-variables.md`
- `docs/manual-visual-test.md`
- `docs/phase-0-1-acceptance.md`
- `docs/deployment.md`

## Manual actions required

1. Tạo Supabase staging và lấy connection string.
2. Chạy database `migrate`, `seed`, `check`, `smoke-test`.
3. Đưa source vào Git repository được kết nối Render/Vercel.
4. Deploy Render, nhập `DATABASE_URL`, tạm đặt CORS origin.
5. Deploy Vercel với `VITE_API_BASE_URL` trỏ Render.
6. Cập nhật Render `CORS_ORIGINS` bằng URL Vercel và redeploy.
7. Chạy `scripts/smoke-production.ps1`.
8. Thực hiện `docs/manual-visual-test.md` trên Chrome ở ba viewport.
9. Chỉ đánh dấu các mục production/visual trong acceptance checklist sau khi
   quan sát thật.
# Revalidation before Phase 2 — 2026-07-28

Phase 0–1 được chạy lại trước khi sửa: frontend lint/typecheck/tests/build và
npm production audit PASS; backend pip/Ruff/format/tests PASS (17 passed,
8 integration skipped vì thiếu `TEST_DATABASE_URL` ở baseline). Source được giữ
nguyên làm nền cho Phase 2.
