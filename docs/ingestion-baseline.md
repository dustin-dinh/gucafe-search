# Ingestion baseline

Ngày chạy: 2026-07-29. Base commit: `efd63cb`. Branch ban đầu: `main`.
Feature branch: `feature/open-poi-ingestion`.

## Frontend

| Command | Kết quả |
|---|---|
| `npm ci` | Pass, 344 packages installed |
| `npm run lint` | Pass |
| `npm run typecheck` | Pass |
| `npm test -- --run` | Pass, 4 files / 15 tests |
| `npm run build` | Pass, Vite 7.3.6 |

Vitest lần đầu bị sandbox chặn quyền đọc `vite.config.ts`; chạy lại ngoài
sandbox pass. Build có cảnh báo chunk MapLibre lớn hơn 500 kB, không phải lỗi
Critical/High và đã tồn tại trước ingestion.

## Backend

| Command | Kết quả |
|---|---|
| `python -m pip check` | Pass |
| `python -m ruff check .` | Pass |
| `python -m ruff format --check .` | Pass, 45 files |
| `python -m pytest` | Pass, 29 passed / 9 integration skipped |

Python backend là 3.13.0; máy không có Python được đăng ký với `py -0p`.
Integration PostgreSQL skip đúng cấu hình vì chưa đặt `TEST_DATABASE_URL`.

## Project

`docker compose config` pass. Docker CLI 29.5.3 có mặt nhưng daemon không chạy;
điều này không chặn batch ingestion local và không có thay đổi Docker production.

Không phát hiện lỗi Critical/High trước khi triển khai.
