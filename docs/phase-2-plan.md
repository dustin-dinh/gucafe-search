# Phase 2 Plan — Data & Admin System

## Scope

Phase 2 chỉ gồm admin authentication/authorization và quản lý dữ liệu quán:
thông tin chung, ảnh URL, social links, giờ mở cửa, tiện ích, điểm gu, import
JSON và audit cơ bản. Review/favorite/community/AI/payment không thuộc phase này.

## Delivery slices

1. Migration 002, migration tracking/checksum và create-admin command.
2. Argon2 + JWT Bearer authentication và database-backed authorization.
3. Admin cafe CRUD, related-data API và atomic JSON import.
4. Lazy-loaded admin frontend với protected routes.
5. Backend/frontend tests, CORS Authorization, security/deployment docs.

## Acceptance

- Unit gates, frontend build, migration/seed idempotency và Docker image phải PASS.
- Integration test chỉ SKIP khi thiếu `TEST_DATABASE_URL`.
- Không đánh dấu production complete trước Supabase/Render/Vercel/visual smoke.
