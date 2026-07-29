# GuCafe Finder v0.2.0 Production Acceptance

Ngày cập nhật: 2026-07-29.

Chỉ đánh dấu `[x]` khi đã chạy trên target/public URL thật. Local PostgreSQL,
Docker và quality gates không được dùng để suy diễn production acceptance.

## Supabase

- [ ] Project created
- [ ] Direct connection verified
- [ ] Session pooler verified
- [ ] Migration 001 applied
- [ ] Migration 002 applied
- [ ] Seed applied
- [ ] PostGIS verified
- [ ] Database smoke test passed
- [ ] Admin created

## Render

- [ ] Service deployed
- [ ] Health endpoint passed
- [ ] PostgreSQL mode confirmed
- [ ] JWT configured
- [ ] CORS configured
- [ ] Anonymous admin endpoint returns 401

## Vercel

- [ ] Frontend deployed
- [ ] API URL configured
- [ ] Homepage passed
- [ ] Direct cafe route passed
- [ ] Direct admin route passed

## Production

- [ ] Smoke script passed
- [ ] Admin login passed
- [ ] Admin CRUD passed
- [ ] Desktop visual passed
- [ ] Tablet visual passed
- [ ] Mobile visual passed
- [ ] Geolocation allow passed
- [ ] Geolocation deny passed
- [ ] No critical browser console errors

## Local readiness evidence

- [x] Git `main` matches `origin/main`
- [x] Frontend lint/typecheck/tests/build
- [x] npm production audit — 0 vulnerabilities
- [x] Backend pip/Ruff/format/default tests
- [x] Local PostGIS migration tracking — 001/002
- [x] Local seed idempotency and database smoke
- [x] Local PostgreSQL integration tests — 9/9
- [x] Docker Compose config and image build
- [x] Smoke script contract on local PostgreSQL/Vite preview
- [x] Tracked-source secret scan

Production remains `READY_FOR_MANUAL_DEPLOYMENT`.
