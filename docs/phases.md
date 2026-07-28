# Roadmap

## Phase 0: Foundation & deployment baseline

Trạng thái V0.1: **đã làm**.

- Monorepo frontend/backend/database/docs/scripts.
- FastAPI contract, mock mode, test/lint/build/CI.
- Docker, Vercel và Render configuration.

## Phase 1: Cafe Map MVP

Trạng thái V0.1: **đã làm phần public discovery**.

- Bản đồ marker/popup, danh sách, tìm kiếm, vibe/price filters.
- Trang chi tiết và định vị trình duyệt.
- Còn lại: distance/open-now filter và dữ liệu production.

## Phase 2: Data & Admin

Trạng thái: **chưa làm**.

- Hoàn thiện PostgreSQL/PostGIS repository và Alembic revision.
- Admin CRUD, import có provenance, quản lý ảnh URL và xác minh dữ liệu.

## Phase 3: Taste filtering & ranking

Trạng thái: **chưa làm**. Chuẩn hóa vibe score, ranking có giải thích và
evaluation dataset.

## Phase 4: Natural-language search

Trạng thái: **chưa làm**. Chỉ triển khai sau khi có dữ liệu/metrics; tránh model
nặng trong Render web service.

## Phase 5: Personalization & community

Trạng thái: **chưa làm**. Authentication, favorites, reviews, reports và
personalization có kiểm soát quyền riêng tư.
