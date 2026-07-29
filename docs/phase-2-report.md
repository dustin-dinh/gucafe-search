# Phase 2 Report

## 1. Scope

Data & Admin System; không triển khai feature Phase 3–5.

## 2. Authentication

Argon2 password hash, HS256 JWT Bearer, 60 phút mặc định.

## 3. Authorization

`get_current_user` xác minh token rồi đọc user/role/is_active từ PostgreSQL;
`require_admin` bảo vệ toàn bộ admin API.

## 4. Admin Frontend

Nhánh `/admin` lazy-loaded, token trong sessionStorage, redirect login khi 401.

## 5. Cafe CRUD

List/search/filter/pagination, create, get, PUT/PATCH và DELETE soft-hide.

## 6. Images

CRUD image URL; chỉ một cover nhờ partial unique index hiện hữu.

## 7. Social Links

CRUD platform/url/official; unique platform theo quán.

## 8. Opening Hours

Replace theo ngày; hỗ trợ qua nửa đêm, closed day dùng null time.

## 9. Amenities

CRUD catalogue và replace assignments theo quán.

## 10. Vibe Scores

Đọc catalogue, replace score chính xác `0..1`, source `admin`.

## 11. Import

JSON body, dry-run, lỗi theo index, limit 500 và transaction atomic.

## 12. Database Migration

`002_admin_system.sql` thêm active/login/audit fields, status hidden, admin vibe
source, audit log và updated-at triggers. Runner track version/name/SHA-256.

## 13. Tests

Backend default suite: 29 PASS, 9 integration SKIP đúng khi thiếu URL. Suite
integration riêng với local PostGIS: 9/9 PASS, gồm login/create/soft-delete DB
thật. Frontend: 15/15 PASS; lint/typecheck/build PASS; npm audit 0.

## 14. Security

Không default password/admin, không tin role từ token/body, parameterized SQL,
explicit CORS và production JWT fail-fast.

## 15. Performance

Một worker, pool nhỏ, admin pagination và admin frontend code-split.

## 16. Deployment Changes

Render thêm generated `JWT_SECRET`; migration 002 phải chạy trước tạo admin.

## 17. Known Limitations

JWT chưa có revocation; admin UI desktop-first; ảnh chỉ quản lý URL; import chỉ
JSON; frontend related-data editor dùng replace đơn giản.

## 18. Manual Verification

Supabase/Render/Vercel/public CORS/browser visual: NOT RUN cho đến khi có
credential và public URL. Local migration 001→002, seed hai lần, PostGIS checks,
Docker build, mock smoke và PostgreSQL smoke: PASS.

Revalidation 2026-07-29: frontend 15/15, backend 29 pass/9 integration skip,
local PostgreSQL integration 9/9, migration tracking 2, cafe 12, vibe 4,
PostGIS 3.4, Docker Compose config và image build PASS. Secret scan không thấy
credential thật. Cloud/admin production/visual vẫn NOT RUN vì credential,
connection string và public URL đều không có.

## 19. Definition of Done

`PHASE 2 CODE STATUS: COMPLETED` sau khi Git push thành công.
`PRODUCTION STATUS: READY_FOR_MANUAL_DEPLOYMENT`.

## 20. Next Phase

Triển khai staging public, chạy smoke/visual checklist rồi mới xem xét Phase 3.
