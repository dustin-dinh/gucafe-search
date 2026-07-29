# GuCafe Finder v0.2.0 Deployment Environment Status

Ngày kiểm tra: 2026-07-29.

Chỉ trạng thái hiện diện được ghi lại; không có giá trị secret hoặc connection
string nào được in hay lưu vào file này.

| Biến | Trạng thái |
|---|---|
| `SUPABASE_DIRECT_DATABASE_URL` | NOT SET |
| `SUPABASE_POOLER_DATABASE_URL` | NOT SET |
| `DATABASE_URL` | NOT SET |
| `TEST_DATABASE_URL` | NOT SET |
| `JWT_SECRET` | NOT SET |
| `RENDER_API_KEY` | NOT SET |
| `RENDER_TOKEN` | NOT SET |
| `VERCEL_TOKEN` | NOT SET |
| `FRONTEND_URL` | NOT SET |
| `BACKEND_URL` | NOT SET |

## Tool/account status

| Hạng mục | Trạng thái |
|---|---|
| Supabase CLI | NOT FOUND |
| Render CLI | NOT FOUND |
| Vercel CLI | NOT FOUND |
| Render authenticated account/token | NOT AVAILABLE |
| Vercel authenticated account/token | NOT AVAILABLE |
| Browser automation | NOT AVAILABLE — browser discovery returned no browser |
| Docker Desktop | AVAILABLE — engine verified |

## Kết luận

`MANUAL ACTION REQUIRED`: môi trường hiện tại không có quyền tạo Supabase
project, chạy migration trên Supabase hoặc deploy Render/Vercel. Không có URL
public nào để chạy production smoke/visual acceptance.
