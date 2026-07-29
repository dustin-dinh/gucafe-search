# Deployment staging

Không có production URL hard-code trong source. Cần deploy theo thứ tự database
→ backend → frontend → cập nhật CORS → smoke test.

Trạng thái xác minh ngày 2026-07-29: `READY_FOR_MANUAL_DEPLOYMENT`. Môi trường
không có Supabase connection string, Render/Vercel credential hoặc public URL;
không có bước cloud nào được đánh dấu PASS.

## 1. Supabase

Làm theo [supabase-setup.md](supabase-setup.md):

```powershell
$env:DATABASE_URL = "<SUPABASE_DATABASE_URL>"
.\scripts\database.ps1 migrate
.\scripts\database.ps1 seed
.\scripts\database.ps1 check
.\scripts\database.ps1 smoke-test
```

Giữ connection string ở local environment/secret manager. Với backend persistent
trên mạng IPv4, ưu tiên Supavisor session pooler; direct connection phù hợp cho
migration khi máy có IPv6.

## 2. Render backend

`backend/render.yaml` khai báo Docker web service Free, `rootDir: backend`,
Dockerfile path, health check `/health` và các secret `sync: false`. Render sẽ
dùng `CMD` trong Dockerfile: một Uvicorn worker, bind `0.0.0.0`, đọc `$PORT`,
không reload.

Nếu tạo service thủ công:

1. Kết nối Git repository.
2. Blueprint Path: `backend/render.yaml`; Root Directory: `backend`.
3. Runtime: Docker; Dockerfile: `backend/Dockerfile` nếu Root Directory để trống,
   hoặc `./Dockerfile` nếu root là `backend`; build context `.`.
4. Instance: Free; Health Check Path: `/health`.
5. Đặt environment theo [environment-variables.md](environment-variables.md).
6. Deploy và ghi lại `https://<service>.onrender.com`.
7. Kiểm tra `/health` và `/api/v1/cafes`.

Checklist chi tiết: [render-manual-deployment.md](render-manual-deployment.md).

Render yêu cầu secret có `sync: false` được nhập lúc tạo Blueprint; secret cho
service hiện hữu phải cập nhật trong Dashboard. Xem
[Blueprint specification](https://render.com/docs/blueprint-spec) và
[Docker on Render](https://render.com/docs/docker).

## 3. Vercel frontend

1. Import Git repository và chọn Root Directory `frontend`.
2. Framework: Vite.
3. Build Command: `npm run build`.
4. Output Directory: `dist`.
5. Đặt:

```env
VITE_API_BASE_URL=https://<render-service>.onrender.com/api/v1
```

6. Deploy và ghi lại URL Vercel.
7. `vercel.json` rewrite mọi route về `index.html`, nên reload
   `/cafes/goc-nho-uit` không 404.

Checklist chi tiết: [vercel-manual-deployment.md](vercel-manual-deployment.md).

Sau khi đổi environment variable cần redeploy vì Vite đóng biến vào bundle tại
build time. Xem [Vite on Vercel](https://vercel.com/docs/frameworks/frontend/vite)
và [Vercel rewrites](https://vercel.com/docs/routing/rewrites).

## 4. Cập nhật production CORS

Trên Render đặt:

```env
CORS_ORIGINS=https://<vercel-staging-domain>
```

Không thêm dấu `/` cuối và không dùng wildcard. Redeploy backend nếu Render
không restart tự động.

## 5. Production smoke test

```powershell
$env:FRONTEND_URL = "https://<vercel-domain>"
$env:BACKEND_URL = "https://<render-service>.onrender.com"
.\scripts\smoke-production.ps1
```

Script retry `/health` tối đa 6 lần cho Render cold start, timeout từng request,
kiểm tra health contract V0.2/PostgreSQL, API list/filter/detail, anonymous admin
401, frontend home/direct detail/direct admin, CORS preflight/GET hợp lệ và từ
chối origin không hợp lệ.
# Phase 2 deployment order

1. Đặt `DATABASE_URL`, `JWT_SECRET`, explicit `CORS_ORIGINS`.
2. Chạy `scripts/database.ps1 migrate`; xác minh migration 001 và 002 trong
   `schema_migrations`.
3. Chạy seed hai lần và smoke-test.
4. Tạo admin bằng `backend/scripts/create_admin.py`; không seed password.
5. Deploy Render/Vercel, chạy public CORS/smoke và visual checklist.
