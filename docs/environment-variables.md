# Biến môi trường

Không commit `.env`, connection string, password hoặc token. Frontend không dùng
Supabase SDK nên không cần Supabase anon key hay service-role key.

## Local mock

Backend dùng giá trị mặc định hoặc:

```env
APP_NAME=GuCafe API
APP_VERSION=0.2.0
APP_ENV=development
DEBUG=false
DATA_SOURCE=mock
DATABASE_URL=
CORS_ORIGINS=http://localhost:5173
LOG_LEVEL=INFO
```

Frontend:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Local PostgreSQL

Đặt trong PowerShell session, không ghi vào source:

```powershell
$env:DATA_SOURCE = "postgres"
$env:DATABASE_URL = "postgresql+psycopg://<user>:<password>@<host>:<port>/<database>"
$env:TEST_DATABASE_URL = $env:DATABASE_URL
```

`TEST_DATABASE_URL` chỉ dùng cho `pytest -m integration`.

## Supabase staging

`DATABASE_URL` là PostgreSQL connection string lấy từ nút **Connect** trong
Supabase Dashboard. Dùng direct connection cho migration khi máy có IPv6; dùng
Supavisor session pooler cho Render hoặc mạng IPv4. Không đưa URL này vào
frontend.

## Render staging

| Biến | Giá trị |
|---|---|
| `APP_NAME` | `GuCafe API` |
| `APP_VERSION` | `0.2.0` |
| `APP_ENV` | `production` |
| `DEBUG` | `false` |
| `DATA_SOURCE` | `postgres` |
| `DATABASE_URL` | Secret Supabase connection string |
| `JWT_SECRET` | Secret ngẫu nhiên do Render tạo hoặc secret manager cung cấp |
| `JWT_ALGORITHM` | `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `CORS_ORIGINS` | URL Vercel staging, không có dấu `/` cuối |
| `LOG_LEVEL` | `INFO` |

`DATABASE_URL` và `CORS_ORIGINS` được khai báo `sync: false`; `JWT_SECRET` dùng
`generateValue: true` trong Blueprint. Không sao chép các giá trị này vào source
hoặc frontend.

## Vercel staging

```env
VITE_API_BASE_URL=https://<render-service>.onrender.com/api/v1
```

Biến Vite được đóng vào bundle tại build time; thay đổi biến trên Vercel phải
redeploy mới có hiệu lực. Client tự loại bỏ dấu `/` cuối, nhưng cấu hình chuẩn
vẫn nên dùng URL HTTPS và kết thúc bằng `/api/v1`.

Tài liệu tham khảo: [Supabase database connections](https://supabase.com/docs/guides/database/connecting-to-postgres),
[Render environment variables](https://render.com/docs/configure-environment-variables),
[Vercel environment variables](https://vercel.com/docs/environment-variables).
# Phase 2 admin variables

| Biến | Bắt buộc | Mô tả |
|---|---|---|
| `JWT_SECRET` | Production/admin | Secret ngẫu nhiên để ký JWT; không có default |
| `JWT_ALGORITHM` | Không | Chỉ hỗ trợ `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Không | Mặc định 60 |
| `ADMIN_IMPORT_MAX_RECORDS` | Không | Mặc định 500 |
