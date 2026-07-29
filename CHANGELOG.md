# Changelog

## [Unreleased]

- Thêm pipeline open-POI local cho Overture Maps Places và OpenStreetMap/
  Overpass: boundary, cache, normalization, rule-based classification,
  spatial/fuzzy deduplication, CSV UTF-8 BOM, report và review sample.
- Bổ sung unit test offline cho schema Overture cũ/mới, Overpass node/way/
  relation, tiếng Việt, phone/address/URL, distance, dedup và CSV contract.
- Crawl TP.HCM với Overture release `2026-07-22.0` và OSM, xuất 33.304
  candidate local chưa xác minh; output crawl được ignore Git.
- Sửa Render Blueprint monorepo để Dockerfile/context đúng theo `rootDir`.
- Mở rộng production smoke test cho health contract V0.2, anonymous admin 401,
  direct admin route, authorized GET và invalid-origin CORS.
- Bổ sung production acceptance/report và hướng dẫn deploy thủ công cho
  Supabase, Render, Vercel khi môi trường không có credentials.

## [0.2.0] - 2026-07-28

- Thêm Argon2 password hashing, JWT Bearer auth, database-backed admin role và
  script tạo/cập nhật admin không nhận password qua command line.
- Thêm protected admin frontend: login, danh sách, create/edit/hide quán và trang
  chi tiết quản lý ảnh, social links, giờ mở cửa, tiện ích, điểm gu.
- Thêm admin API, JSON import dry-run/atomic, pagination và CORS Authorization.
- Thêm migration 002, migration tracking/checksum, audit fields/log và trigger
  `updated_at`.
- Thêm test Phase 2 backend/frontend và tài liệu admin/security/deployment.

## [0.1.0] - 2026-07-28

- Khởi tạo React/Vite frontend với tìm kiếm, lọc, bản đồ và trang chi tiết.
- Khởi tạo FastAPI backend với mock repository, PostgreSQL scaffold và API tests.
- Bổ sung 12 quán mẫu khu vực Thủ Đức.
- Bổ sung PostgreSQL/PostGIS schema, seed, Docker, CI và deployment configs.
- Bổ sung tài liệu kiến trúc, API, database, deployment và roadmap.
- Hoàn thiện PostgreSQL read repository với OR vibe filtering và pool nhỏ.
- Bổ sung idempotent image/opening-hour seed, database runner và smoke checks.
- Bổ sung PostgreSQL integration tests, production smoke scripts và staging docs.
- Lazy-load MapLibre thành chunk riêng và bổ sung manual visual checklist.
- Hoàn tất pre-deployment audit: chặn HTML injection trong popup, cleanup marker,
  cache mock repository, chuẩn hóa API base URL và CORS read-only.
- Đồng bộ PostgreSQL seed với mock data, thêm parity integration test và sửa ORM/
  ERD theo schema PostGIS.
- Bổ sung Docker ignore, Render root config, CORS/API tests và đầy đủ CI gates.
- Nâng toolchain ESLint tương thích để audit cả production lẫn dev dependency
  đều không còn vulnerability đã biết tại thời điểm kiểm tra.
