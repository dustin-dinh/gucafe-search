# Phase 0–1 acceptance

Ngày cập nhật: 2026-07-28.

- [x] Pre-deployment source/config/security audit
- [x] Final frontend/backend quality gates
- [x] Local mock mode
- [x] Local PostgreSQL mode
- [x] Migration
- [x] Seed
- [x] PostGIS query
- [x] PostgreSQL integration tests
- [x] Backend Docker
- [ ] Supabase staging
- [ ] Render deployment
- [ ] Vercel deployment
- [ ] Production CORS
- [ ] Production smoke test
- [ ] Visual desktop test
- [ ] Visual mobile test
- [ ] Geolocation allowed
- [ ] Geolocation denied
- [ ] No critical browser console errors

Các mục `[x]` đã được chạy thật trên PostGIS 3.4 container local. Các mục
production/visual giữ `[ ]` vì máy không có credentials, CLI hoặc browser
session; local production smoke script đã PASS nhưng không được dùng để đánh dấu
production public. Không suy diễn visual từ build/test.
