# Security

## Authentication

- Password hash bằng Argon2; không log, trả về hoặc lưu password plaintext.
- JWT HS256 bắt buộc có `sub`, `iat`, `exp`; algorithm được allowlist.
- `JWT_SECRET` không có default trong app và production fail-fast khi thiếu.
- JWT stateless; logout chỉ xóa token phía client, chưa có server revocation.

## Authorization

- Mọi `/api/v1/admin/*` đi qua `require_admin`.
- Token chỉ xác định user ID; `is_active` và role được đọc lại từ PostgreSQL.
- Client không thể chọn role, `created_by` hoặc `updated_by`.

## Data boundary

- Pydantic validate coordinate, price, rating, status, URL, time và vibe score.
- SQL dùng bind parameter; không nối input người dùng vào SQL.
- Import chỉ nhận JSON body, không nhận path/file server, giới hạn record và
  rollback toàn transaction khi insert lỗi.
- Ảnh chỉ lưu URL, không ghi upload vào Render filesystem.

## CORS và secrets

- Explicit origins, không wildcard và không credentials cookie.
- Cho `Authorization`, `Content-Type`, `Accept` và preflight cần thiết.
- Secret chỉ đặt qua environment dashboard/local `.env`; example là placeholder.
