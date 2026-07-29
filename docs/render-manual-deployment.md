# Render Manual Deployment — GuCafe API v0.2.0

Trạng thái: `NOT RUN — account/token unavailable`.

## Service

| Thiết lập | Giá trị |
|---|---|
| Repository | `https://github.com/dustin-dinh/gucafe-search.git` |
| Branch | `main` |
| Blueprint Path | `backend/render.yaml` |
| Root Directory | `backend` |
| Runtime | Docker |
| Plan | Free |
| Dockerfile Path | `./Dockerfile` |
| Docker Build Context | `.` |
| Build Command | Docker/Blueprint mặc định |
| Start Command | Dockerfile `CMD` |
| Health Check Path | `/health` |

Dockerfile chạy một Uvicorn worker, bind `0.0.0.0`, đọc `PORT`, không reload và
không lưu dữ liệu ứng dụng trên filesystem.

## Environment variables

Giá trị thường:

```env
APP_NAME=GuCafe API
APP_VERSION=0.2.0
APP_ENV=production
DEBUG=false
DATA_SOURCE=postgres
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
LOG_LEVEL=INFO
```

Secret/dashboard values:

```text
DATABASE_URL=<SUPABASE_SESSION_POOLER_URL>
JWT_SECRET=<GENERATED_RANDOM_SECRET>
CORS_ORIGINS=<EXACT_VERCEL_ORIGIN>
```

- Không commit ba giá trị trên.
- Dùng Supavisor session pooler cổng 5432 nếu Render cần IPv4.
- Không dùng transaction pooler cổng 6543 cho service FastAPI persistent này.
- `CORS_ORIGINS` không có dấu `/` cuối và không dùng `*`.

## Deploy và verify

1. Import/sync Blueprint đúng repository và branch; không tạo service trùng tên.
2. Nhập `DATABASE_URL`, tạo `JWT_SECRET`, nhập explicit `CORS_ORIGINS`.
3. Deploy và chờ health check ổn định.
4. Ghi lại URL thật dạng `https://<service>.onrender.com`.
5. Xác minh:

```text
GET /health
200 {"status":"ok","version":"0.2.0","data_source":"postgres"}

GET /api/v1/health
200

GET /api/v1/cafes
200

GET /api/v1/admin/cafes
401 khi không có Bearer token
```

6. Sau khi có Vercel URL, cập nhật `CORS_ORIGINS` rồi redeploy/restart.
7. Không ghi PASS nếu chưa kiểm tra URL public thật và logs thật.

Tham khảo: [Render Blueprint YAML Reference](https://render.com/docs/blueprint-spec),
[Render monorepo support](https://render.com/docs/monorepo-support).
