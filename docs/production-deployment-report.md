# GuCafe Finder v0.2.0 Production Deployment Report

Ngày chạy: 2026-07-29.

## 1. Executive Summary

Status: `READY_FOR_MANUAL_DEPLOYMENT`.

Source, local PostgreSQL/PostGIS, quality gates, Docker image, deployment config
và runbook đã được xác minh/cập nhật. Supabase, Render và Vercel không được
deploy vì môi trường không có connection string, account/token hoặc public URL.
Không có deployment success nào được tuyên bố.

## 2. Deployment Scope

- Revalidate Git/source và Phase 2 V0.2.0.
- Chạy frontend/backend/project/Docker gates.
- Kiểm tra secret và trạng thái credential không lộ giá trị.
- Xác minh local migration 001–002, checksum tracking, seed, PostGIS và
  integration tests.
- Chuẩn hóa Render/Vercel config, production smoke và manual runbook.
- Không bắt đầu Phase 3.

## 3. Baseline Quality Gates

| Gate | Kết quả |
|---|---|
| Git | PASS — `main`, clean, fetch thành công, `0/0` divergence |
| Frontend lint | PASS |
| Frontend typecheck | PASS |
| Frontend tests | PASS — 15/15 |
| Frontend build | PASS |
| npm audit `--omit=dev` | PASS — 0 vulnerability |
| Backend pip check | PASS |
| Backend Ruff lint | PASS |
| Backend Ruff format | PASS — 45 files |
| Backend default tests | PASS — 29 pass, 9 integration skip |
| Project `scripts/check.ps1` | PASS |
| Docker Compose config | PASS |
| Docker build | PASS — `gucafe-api-v020` |

Vitest lần đầu bị filesystem sandbox chặn khi esbuild đọc config; chạy lại ngoài
sandbox đã PASS. Docker daemon ban đầu chưa chạy; khởi động Docker Desktop rồi
build đã PASS.

## 4. Supabase

`NOT RUN — SUPABASE_DIRECT_DATABASE_URL và SUPABASE_POOLER_DATABASE_URL đều
NOT SET`.

Không tạo project/URL giả. Direct connection dành cho migration/seed/admin;
Supavisor session pooler dành cho Render persistent backend trên IPv4.

## 5. Database Migration

Supabase: `NOT RUN — connection string unavailable`.

Local PostGIS:

- Migration 001: tracked, lần chạy lại `SKIP`.
- Migration 002: tracked, lần chạy lại `SKIP`.
- `schema_migrations`: 2 rows.
- Checksum enforcement: runner active.

## 6. Seed Data

Supabase: `NOT RUN`.

Local seed chạy hai lần: PASS/PASS. Smoke xác minh cafe 12, vibe 4, mỗi cafe có
image/opening hours, ít nhất 2 amenities và ít nhất 1 vibe; invalid coordinate
0 và orphan relationship 0.

## 7. Admin Creation

`NOT RUN — Supabase database unavailable and interactive production password
must be supplied by an authorized operator`.

Không tạo password mặc định, không truyền password qua command line và không
ghi password/hash vào report.

## 8. Render Deployment

`NOT RUN — RENDER_API_KEY/RENDER_TOKEN NOT SET, Render CLI NOT FOUND`.

Readiness fix: với `rootDir: backend`, `dockerfilePath` là `./Dockerfile` và
`dockerContext` là `.`. Docker image build local PASS.

## 9. Vercel Deployment

`NOT RUN — VERCEL_TOKEN NOT SET, Vercel CLI NOT FOUND`.

`frontend/vercel.json`, Vite build, output `dist` và SPA rewrites đã được
xác minh tĩnh/build local.

## 10. CORS

Production: `NOT RUN — chưa có Vercel/Render URL`.

Source dùng explicit origins, không wildcard/credentials, cho Authorization và
các admin methods. Backend CORS tests PASS. Smoke script đã được mở rộng để
kiểm tra preflight, authorized GET và invalid origin.

## 11. Production Smoke Test

`NOT RUN — FRONTEND_URL và BACKEND_URL đều NOT SET`.

Script hiện kiểm tra health contract V0.2/PostgreSQL, cafe list/filter/detail,
anonymous admin 401, frontend home/direct cafe/direct admin và CORS hợp lệ/sai.
Contract mới đã chạy với local PostgreSQL-backed API và Vite preview: PASS cho
toàn bộ 12 checks; kết quả local này không được tính là production smoke.

## 12. Admin Smoke Test

`NOT RUN — production admin/database/public URL unavailable`.

Local PostgreSQL integration test tạo/login admin tạm, tạo draft, soft-hide và
dọn dữ liệu: PASS; đây không phải production acceptance.

## 13. Visual Verification

`NOT RUN — browser discovery returned no available browser and no production
URL exists`.

Desktop/tablet/mobile, MapLibre, marker/popup/card focus, geolocation và console
đều giữ trạng thái chưa xác minh.

## 14. Security Verification

- Tracked source keyword/high-risk pattern scan: PASS.
- Không thấy private key, GitHub/OpenAI/Supabase token hay JWT thật.
- PostgreSQL URL matches chỉ là local Compose/test/example placeholders.
- `.env` thật không được tracked.
- Frontend không chứa database/JWT/service-role secret.
- Production debug config: `false`.

## 15. Issues Found

1. Render Dockerfile path không tương thích với `rootDir` theo monorepo config:
   FIXED.
2. Smoke script thiếu anonymous admin, admin direct route và negative CORS:
   FIXED.
3. README/environment docs còn `APP_VERSION=0.1.0`: FIXED.
4. Cloud credentials/public URL/browser: MANUAL ACTION REQUIRED.

Không còn Critical/High source issue được phát hiện trong lần chạy này.

## 16. Changes Applied

- Sửa `backend/render.yaml`.
- Mở rộng `scripts/smoke-production.ps1`.
- Đồng bộ README/changelog/deployment/Supabase/environment/Phase 2 docs.
- Tạo environment status, Render/Vercel manual, production acceptance và report.

## 17. Public URLs

| URL | Giá trị |
|---|---|
| Frontend | NOT AVAILABLE |
| Backend | NOT AVAILABLE |
| Health | NOT AVAILABLE |
| Admin login | NOT AVAILABLE |

## 18. Items Not Verified

- Supabase project/direct/session connection.
- Supabase migrations/seed/PostGIS/admin.
- Render deployment, health, logs và PostgreSQL mode.
- Vercel deployment/direct routes/API bundle configuration.
- Public CORS/smoke/admin CRUD.
- Production visual/browser console/geolocation.

## 19. Manual Actions Required

1. Tạo/chọn Supabase staging; export direct và session pooler URL trong local
   secret store, không commit.
2. Chạy `database.ps1` migrate hai lần, seed hai lần, check và smoke-test bằng
   direct URL.
3. Tạo admin bằng prompt ẩn trên direct URL.
4. Deploy Render theo `render-manual-deployment.md`.
5. Deploy Vercel theo `vercel-manual-deployment.md`.
6. Cập nhật exact Vercel origin trên Render và redeploy.
7. Chạy production smoke/admin/visual checklist bằng URL thật.
8. Chỉ khi toàn bộ acceptance pass mới tạo tag `v0.2.0`.

## 20. Final Verdict

- Phase 0–1: VERIFIED.
- Phase 2 code: COMPLETED.
- Production: READY_FOR_MANUAL_DEPLOYMENT.
- Version: 0.2.0.
