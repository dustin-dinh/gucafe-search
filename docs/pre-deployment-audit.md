# GuCafe Finder Pre-deployment Audit

Ngày audit: 2026-07-28
Trạng thái kết luận: `READY_FOR_MANUAL_DEPLOYMENT`

## 1. Executive Summary

Đã đọc trực tiếp 103 file nguồn/cấu hình/tài liệu baseline (không tính
`node_modules`, `.venv`, `dist` và cache), chạy baseline trước sửa, sửa toàn bộ
lỗi High/Medium xác minh được và chạy lại full gate.

Không còn Critical/High/Medium mở. Frontend, backend, PostgreSQL/PostGIS local,
Docker image và local production smoke đều PASS. Supabase, Render, Vercel,
browser visual và PlantUML render chưa chạy nên không được đánh dấu PASS.

## 2. Audit Scope

- Repository: frontend, backend, database, docs, scripts, CI và deployment config.
- Runtime: mock và PostgreSQL repository.
- Gates: npm, ESLint, TypeScript, Vitest, npm audit, pip check, Ruff, Pytest.
- Data: migration trống, seed hai lần, PostGIS, parity mock/PostgreSQL.
- Packaging: Docker Compose config, image build, mock/PostgreSQL container smoke.
- Không nằm trong scope audit Phase 0–1: deploy public và AI. Auth/Admin Phase 2
  được kiểm tra riêng trong `phase-2-report.md`.

## 3. Repository Structure

Các thư mục `frontend/`, `backend/`, `database/`, `docs/`, `scripts/`,
`.github/` tách đúng trách nhiệm. `node_modules`, `.venv`, `dist`, Python cache
đang tồn tại cục bộ do chạy gate nhưng đã được `.gitignore` loại trừ. Git đã
được khởi tạo an toàn sau audit; origin chính thức đang trống.

Các file lớn nhất ngoài dependency/build cache:

| File | Bytes | Đánh giá |
|---|---:|---|
| `USECASE.png` | 1,277,513 | Diagram artifact có chủ đích |
| `ERD.png` | 1,089,308 | Diagram artifact có chủ đích |
| `frontend/package-lock.json` | 191,298 | Lockfile bắt buộc |
| `database/seeds/cafes.sample.sql` | 16,702 | Seed 12 cafe và quan hệ |
| `backend/app/data/cafes.sample.json` | 11,894 | Mock data V0.1 |

Hai bản PlantUML ở root và `docs/diagrams/` có hash giống nhau; giữ để tương
thích artifact cũ, đồng thời đã cập nhật đồng bộ để không drift.

## 4. Secret Scan

Đã quét các pattern password/passwd/secret/token/API key/service role/database
URL/PostgreSQL/Supabase/Render/Vercel/auth/bearer/private/access key.

- Không thấy credential Supabase/Render/Vercel hoặc private key thật.
- `postgres/postgres` chỉ xuất hiện trong Docker Compose local và test placeholder.
- `.env.example` chỉ chứa placeholder; không có `.env` secret trong source.
- Database runner chỉ in `DATABASE_URL: present|missing`, không in URL.
- Git history: PASS — repository mới, chưa có commit/history cũ để scan.

## 5. Frontend Review

- Router có đúng `/`, `/cafes/:slug`, `*`; Vercel SPA rewrite về `index.html`.
- API client chỉ đọc `VITE_API_BASE_URL`, có fallback `/api/v1`, timeout 12 giây,
  retry hữu hạn và chuẩn hóa dấu `/` cuối.
- Filter search/vibe OR/price/rating/reset không mutate cache.
- Map khởi tạo một lần, remove khi unmount, cleanup marker/listener, dùng
  `[longitude, latitude]`, không yêu cầu geolocation để dùng app.
- Popup dùng DOM `textContent`, không ghép HTML từ dữ liệu.
- Ảnh có alt, fixed height/lazy list image và fallback không lặp `onError`.
- Runtime response schema validation phía client chưa có; xem PERF-002.

## 6. Backend Review

- Luồng đúng `Route → Service → Repository contract → Mock/PostgreSQL`.
- `DATA_SOURCE` là literal `mock|postgres`; mock không cần database, postgres
  báo lỗi rõ nếu thiếu URL.
- Health nhẹ, không query database; `/health` và `/api/v1/health` cùng contract.
- API validate rating/price/limit/offset; error 404 đúng schema, không stack trace.
- Mock repository resolve path theo file và được cache giữa request.
- PostgreSQL query parameterized, count/list dùng cùng where, OR vibe, order ổn
  định, không N+1; `ST_Y`/`ST_X` đúng.
- Engine được cache; pool `2 + 1 overflow`, pre-ping, recycle 300 giây.

## 7. Database Review

- Có đúng `postgis`, `pgcrypto`, 12 bảng và các constraint V0.1.
- `location GEOGRAPHY(POINT, 4326)` có GIST index; insert dùng
  `ST_MakePoint(longitude, latitude)`.
- Composite PK đã bao phủ `favorites.user_id` và
  `cafe_vibe_scores.cafe_id`; index vibe lookup bắt đầu bằng `vibe_tag_id`.
- Migration chỉ dành cho database trống, không idempotent toàn schema.
- Seed upsert cafe, thay lại relationship sample và chạy lần hai không trùng.
- Parity test so sánh 12 slug, tọa độ, giá, rating, vibe, amenities, social links
  và opening hours giữa mock với PostgreSQL.

## 8. Docker Review

- Python 3.12 slim, dependency production riêng, một worker, không reload,
  bind `0.0.0.0`, đọc `$PORT`, chạy user UID 10001.
- `.dockerignore` loại `.env`, `.venv`, test, cache, scripts/Alembic khỏi context.
- Final context khoảng 4.81 kB; image build PASS.
- Mock smoke trả health `mock`, 12 cafe; PostgreSQL smoke trả health `postgres`
  và detail `goc-nho-uit`.

## 9. Render Readiness

`backend/render.yaml` có plan Free, `rootDir: backend`, Dockerfile path,
`/health`, `DATA_SOURCE=postgres`, `DEBUG=false`, đủ biến và secret
`DATABASE_URL`/`CORS_ORIGINS` dùng `sync: false`. Docker CMD dùng một worker và
`$PORT`.

Render deployment: NOT RUN — không có account/token, Git repository hoặc URL.

## 10. Vercel Readiness

`frontend/vercel.json` dùng build `npm run build`, output `dist`, SPA rewrite;
tài liệu yêu cầu root `frontend` và HTTPS API URL kết thúc `/api/v1`. Vite env là
build-time và phải redeploy sau khi đổi.

Vercel deployment/direct public route: NOT RUN — không có account/Git/public URL.

## 11. Supabase Readiness

Tài liệu phân biệt direct/session/transaction pooler, SSL và URL-encoded
password. Runner không log connection string. Migration/seed đã chạy trên
PostGIS local tương đương về extension/schema.

Supabase production test: NOT RUN — không có project/connection string thật.

## 12. CORS Review

CORS parse comma-separated origins và trim whitespace, không wildcard, cho các
method admin cần thiết, explicit Authorization/Content-Type/Accept và không bật
credentials. Năm test bao phủ allow/deny và Authorization preflight. Local
production smoke Phase 0–1 xác minh origin
`http://127.0.0.1:4173`.

Production CORS public: NOT RUN — chưa có Vercel/Render URL.

## 13. CI Review

Workflow chạy push/pull_request, Node 22, Python 3.12, npm/pip cache đúng
lockfile, `npm ci`, lint, typecheck, tests, build, pip check, Ruff lint/format và
Pytest. Integration test skip khi thiếu `TEST_DATABASE_URL`. Không thêm deploy
workflow.

## 14. Documentation Review

README, architecture, database design, deployment, environment, phase report,
acceptance, changelog và hai diagram đã được đồng bộ với source. Báo cáo Phase
0–1 được giữ, không ghi đè; file này là bằng chứng audit mới.

PlantUML static review: PASS. PlantUML render: NOT RUN — Java có nhưng không có
PlantUML executable/JAR.

## 15. Security Review

- Không thấy secret thật; debug production false; admin write API dùng JWT.
- SQL input dùng bind parameters; không server-side fetch URL/upload/path input.
- Popup không còn HTML injection.
- CORS không wildcard/credentials.
- `npm audit` đầy đủ: 0; `npm audit --omit=dev`: 0.
- `pip check`: không có conflict.
- URL social/image hiện đều HTTPS; validation protocol ở write/admin boundary
  thuộc Phase 2 vì V0.1 không có write API.

## 16. Performance Review

- Initial JS: 330.49 kB minified, 104.72 kB gzip.
- MapLibre: lazy chunk 1,056.07 kB minified, 285.96 kB gzip; route detail không
  import component map.
- Ảnh card lazy; Query cache tránh request lặp; MapLibre object ở ref, không state.
- Backend không AI/runtime dependency nặng, mock chỉ 12 record và cache một lần.
- SQL không N+1; pagination tối đa 100; pool nhỏ; một Uvicorn worker.
- Không đưa ra số RAM vì không đo container memory.

## 17. Issues Found

### SEC-001

- ID: SEC-001
- Severity: HIGH
- Area: Frontend MapLibre
- Description: Popup dùng `setHTML` với name/slug từ data source.
- Evidence: Baseline `frontend/src/features/map/CafeMap.tsx` ghép template HTML.
- Impact: Cafe data bị chỉnh sửa có thể tạo stored XSS.
- Fix: Dùng `setDOMContent`, `textContent` và encode slug.
- Status: FIXED
- Files changed: `frontend/src/features/map/CafeMap.tsx`

### DEP-001

- ID: DEP-001
- Severity: HIGH
- Area: Frontend dev dependencies
- Description: Full npm audit báo 5 High qua ESLint/minimatch/brace-expansion.
- Evidence: Baseline `npm audit` chỉ có bản sửa ESLint major.
- Impact: Crafted glob có thể DoS lint/CI; không nằm trong production bundle.
- Fix: Nâng đồng bộ ESLint 10 và các plugin có peer range tương thích, không force.
- Status: FIXED — full và production audit đều 0.
- Files changed: `frontend/package.json`, `frontend/package-lock.json`

### DATA-001

- ID: DATA-001
- Severity: MEDIUM
- Area: PostgreSQL seed
- Description: Amenities, social links, opening hours và một vibe không khớp mock.
- Evidence: Parity integration test ban đầu fail ở `nha-kinh-cafe`.
- Impact: API đổi nội dung khi chuyển `mock` sang `postgres`.
- Fix: Seed relationship chính xác, convergent; thêm parity test.
- Status: FIXED
- Files changed: `database/seeds/cafes.sample.sql`,
  `backend/tests/integration/test_postgres_cafes.py`

### DB-001

- ID: DB-001
- Severity: MEDIUM
- Area: ORM/schema
- Description: ORM scaffold khai báo ARRAY `vibes`/`amenities` không tồn tại.
- Evidence: Migration dùng bảng liên kết `cafe_vibe_scores`/`cafe_amenities`.
- Impact: ORM/Alembic có thể sinh SQL sai schema.
- Fix: Bỏ hai mapped column sai; ERD dùng PostGIS `location`.
- Status: FIXED
- Files changed: `backend/app/db/models/cafe.py`, hai ERD `.puml`

### API-001

- ID: API-001
- Severity: MEDIUM
- Area: Mock repository
- Description: JSON được parse lại khi tạo dependency ở mỗi request.
- Evidence: Baseline `get_repository()` tạo `MockCafeRepository()` trực tiếp.
- Impact: I/O và parse lặp không cần thiết.
- Fix: Cache singleton read-only bằng `lru_cache`; thêm test identity.
- Status: FIXED
- Files changed: `backend/app/api/dependencies.py`, `backend/tests/test_cafes.py`

### QA-001

- ID: QA-001
- Severity: MEDIUM
- Area: Python formatting
- Description: Baseline Ruff format check fail 3 file.
- Evidence: `ruff format --check .` trả exit 1.
- Impact: Final gate/CI đầy đủ không xanh.
- Fix: Chạy Ruff formatter và giữ format check trong gate.
- Status: FIXED
- Files changed: `backend/app/repositories/postgres_cafe_repository.py`,
  `backend/tests/integration/test_postgres_cafes.py`,
  `backend/tests/test_session.py`

### QA-002

- ID: QA-002
- Severity: MEDIUM
- Area: Local gates/CI
- Description: `check` và CI thiếu pip check, Ruff format; local check thiếu audit.
- Evidence: Baseline scripts/workflow không gọi các lệnh trên.
- Impact: Lock/dependency/format regression có thể lọt qua.
- Fix: Bổ sung gate cho PowerShell, shell và GitHub Actions.
- Status: FIXED
- Files changed: `scripts/check.ps1`, `scripts/check.sh`,
  `.github/workflows/ci.yml`

### CORS-001

- ID: CORS-001
- Severity: MEDIUM
- Area: Backend CORS
- Description: Read-only API bật credentials dù không có auth/cookie.
- Evidence: Baseline `allow_credentials=True`.
- Impact: Mở rộng policy không cần thiết và dễ cấu hình sai.
- Fix: Tắt credentials; thêm 4 test allow/deny GET/OPTIONS.
- Status: FIXED
- Files changed: `backend/app/main.py`, `backend/tests/test_cors.py`

### DEPLOY-001

- ID: DEPLOY-001
- Severity: MEDIUM
- Area: Render Blueprint
- Description: Root/context không được khai báo trực tiếp trong Blueprint.
- Evidence: Baseline chỉ có runtime/plan/env, phụ thuộc thao tác Dashboard.
- Impact: Render có thể build sai context trong monorepo.
- Fix: Thêm `rootDir` và `dockerfilePath`; đồng bộ deployment docs.
- Status: FIXED (static config); deploy thật chưa chạy.
- Files changed: `backend/render.yaml`, `docs/deployment.md`, `README.md`

### FE-001

- ID: FE-001
- Severity: LOW
- Area: API client
- Description: Base URL có dấu `/` cuối tạo request `//cafes`.
- Evidence: Baseline nối chuỗi trực tiếp.
- Impact: Một số proxy/backend route không xử lý double slash.
- Fix: Trim trailing slash; thêm test.
- Status: FIXED
- Files changed: `frontend/src/services/api.ts`, `frontend/tests/api.test.ts`

### FE-002

- ID: FE-002
- Severity: LOW
- Area: Image fallback
- Description: Fallback hỏng có thể kích hoạt `onError` lặp.
- Evidence: Handler luôn gán lại placeholder.
- Impact: Request/error lặp.
- Fix: Xóa handler trước khi gán placeholder.
- Status: FIXED
- Files changed: `CafeCard.tsx`, `CafeDetailPage.tsx`

### MAP-001

- ID: MAP-001
- Severity: LOW
- Area: Map lifecycle
- Description: Click listener marker không cleanup tường minh.
- Evidence: Baseline chỉ remove marker.
- Impact: Có thể giữ closure/DOM lâu hơn cần thiết khi data đổi.
- Fix: Remove listener và markers trong effect cleanup.
- Status: FIXED
- Files changed: `frontend/src/features/map/CafeMap.tsx`

### DOCKER-001

- ID: DOCKER-001
- Severity: LOW
- Area: Docker context
- Description: Không có `.dockerignore` rõ ràng.
- Evidence: Baseline Docker context chưa có policy source.
- Impact: Dễ gửi `.env`/`.venv`/cache nếu Dockerfile thay đổi.
- Fix: Thêm allow-by-exclusion file; final context khoảng 4.81 kB.
- Status: FIXED
- Files changed: `backend/.dockerignore`

### DOC-001

- ID: DOC-001
- Severity: LOW
- Area: Docs/diagrams
- Description: Test count cũ, ERD latitude/longitude lệch migration, usecase chưa
  ghi rõ Phase 2+ chưa triển khai.
- Evidence: Direct comparison source/migration/docs.
- Impact: Người deploy hiểu sai trạng thái/schema.
- Fix: Đồng bộ docs, ERD/usecase và giữ báo cáo phase cũ có chỉ dẫn.
- Status: FIXED
- Files changed: README/CHANGELOG và các docs/diagram liên quan.

### PERF-001

- ID: PERF-001
- Severity: INFO
- Area: Frontend bundle
- Description: MapLibre chunk vẫn lớn hơn cảnh báo 500 kB.
- Evidence: Final build 1,056.07 kB minified, 285.96 kB gzip.
- Impact: Map route tải chậm hơn trên mạng yếu.
- Fix: Đã lazy-load; tách sâu hơn không hợp lý trong V0.1.
- Status: ACCEPTED
- Files changed: none

### PERF-002

- ID: PERF-002
- Severity: INFO
- Area: Frontend API boundary
- Description: JSON response được TypeScript cast, chưa runtime-validate toàn schema.
- Evidence: `request<T>()` trả `response.json() as T`.
- Impact: Backend/proxy trả JSON malformed có thể gây UI error.
- Fix: Giữ contract backend cùng monorepo; cân nhắc validator khi API mở rộng.
- Status: OPEN — non-blocking V0.1
- Files changed: none

### VERIFY-001

- ID: VERIFY-001
- Severity: INFO
- Area: Visual/browser
- Description: Không có Chrome/browser automation khả dụng.
- Evidence: Không có browser session/tool.
- Impact: Chưa xác minh map/tile/layout/console/geolocation bằng mắt.
- Fix: Chạy `docs/manual-visual-test.md`.
- Status: NOT RUN
- Files changed: none

### VERIFY-002

- ID: VERIFY-002
- Severity: INFO
- Area: Public deployment
- Description: Không có Supabase/Render/Vercel credentials và URL.
- Evidence: Secret/config scan và môi trường local.
- Impact: Chưa xác minh cold start, public CORS/SSL/direct route.
- Fix: Thực hiện manual deployment checklist.
- Status: NOT RUN
- Files changed: none

### VERIFY-003

- ID: VERIFY-003
- Severity: INFO
- Area: Git history
- Description: Workspace ban đầu không phải Git repository.
- Evidence: Baseline `git rev-parse --is-inside-work-tree` fail.
- Impact: Không có local history để phục hồi.
- Fix: Đã khởi tạo `main`, gắn origin chính thức và xác minh remote trống.
- Status: FIXED
- Files changed: `.git` metadata

### VERIFY-004

- ID: VERIFY-004
- Severity: INFO
- Area: PlantUML
- Description: Không có PlantUML executable/JAR.
- Evidence: Java 17 có, `plantuml` command không có.
- Impact: Chỉ kiểm tra tĩnh syntax/consistency.
- Fix: Render hai diagram ở bước manual nếu cần artifact mới.
- Status: NOT RUN
- Files changed: none

## 18. Changes Applied

- Harden MapLibre popup/lifecycle và image fallback.
- Normalize frontend API URL; thêm API client test.
- Cache mock repository; tắt unnecessary CORS credentials; thêm CORS tests.
- Đồng bộ seed và thêm test parity thứ 8.
- Sửa ORM/ERD drift.
- Thêm `.dockerignore`, Render monorepo root/context.
- Mở rộng local/CI gates.
- Nâng lint toolchain tương thích; audit đầy đủ về 0.
- Đồng bộ README, deployment, database, acceptance, changelog và diagrams.

## 19. Test Results

| Gate | Final result |
|---|---|
| `npm ci` | PASS — 344 packages |
| Frontend lint/typecheck | PASS |
| Frontend tests | PASS — 15/15 sau Phase 2 |
| Frontend build | PASS |
| Full + production npm audit | PASS — 0/0 |
| pip check | PASS |
| Ruff lint/format | PASS — 35 files formatted |
| Backend default suite | PASS — 29 pass, 8 integration skip sau Phase 2 |
| PostgreSQL integration | PASS — 8/8 |
| Migration blank database | PASS |
| Seed first/second run | PASS/PASS |
| PostGIS/spatial/orphan checks | PASS |
| Docker Compose config | PASS |
| Docker image build | PASS |
| Docker mock/PostgreSQL smoke | PASS/PASS |
| `scripts/check.ps1` | PASS |
| Local production smoke | PASS |

Pytest còn warning từ Starlette về TestClient/httpx tương lai và cache permission
của sandbox; không làm fail runtime/test. Không pin workaround giả.

## 20. Items Not Verified

- Supabase production test: NOT RUN — không có project/credential.
- Render deployment: NOT RUN — không có account/Git/public URL.
- Vercel deployment: NOT RUN — không có account/Git/public URL.
- Production CORS/smoke public: NOT RUN — chưa có public URLs.
- Visual desktop/mobile/map/marker/popup/card/geolocation/console: NOT RUN —
  không có browser.
- PlantUML render: NOT RUN — không có PlantUML tool.
- Git history/tracked artifact scan: PASS — repository mới, remote trống.

## 21. Manual Deployment Checklist

1. Đưa source vào Git repository riêng và scan staged files/history trước push.
2. Tạo Supabase staging; chạy migrate, seed, seed, check và smoke-test.
3. Deploy Render từ `backend/render.yaml`; nhập `DATABASE_URL`,
   `CORS_ORIGINS`, xác minh `/health`.
4. Deploy Vercel root `frontend` với HTTPS `VITE_API_BASE_URL` có `/api/v1`.
5. Cập nhật Render CORS bằng đúng Vercel origin, không dấu `/`, redeploy.
6. Chạy `scripts/smoke-production.ps1` với hai public URL.
7. Chạy toàn bộ `docs/manual-visual-test.md` trên Chrome desktop/tablet/mobile.
8. Chỉ sau đó cập nhật các ô production/visual trong acceptance checklist.

## 22. Final Verdict

`READY_FOR_MANUAL_DEPLOYMENT`

Code, tests, local PostgreSQL/PostGIS, seed parity, Docker, configuration và
local smoke đã PASS. Trạng thái không phải “deployed”: dịch vụ public và visual
browser vẫn cần người có account/URL thực hiện, quan sát và ký acceptance.
