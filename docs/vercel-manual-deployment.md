# Vercel Manual Deployment — GuCafe Frontend v0.2.0

Trạng thái: `NOT RUN — account/token unavailable`.

## Project

| Thiết lập | Giá trị |
|---|---|
| Repository | `https://github.com/dustin-dinh/gucafe-search.git` |
| Branch | `main` |
| Root Directory | `frontend` |
| Framework Preset | Vite |
| Install Command | `npm ci` |
| Build Command | `npm run build` |
| Output Directory | `dist` |

`frontend/vercel.json` rewrite route ứng dụng về `/index.html`, nên direct
route `/cafes/goc-nho-uit` và `/admin/login` phải trả frontend thay vì 404.

## Environment variable

```env
VITE_API_BASE_URL=https://<render-service>.onrender.com/api/v1
```

- Chỉ dùng Render HTTPS URL thật.
- Không đưa Supabase URL, password, service-role key, JWT secret hoặc Render
  token vào Vercel/frontend.
- Vite đóng biến này vào bundle; đổi giá trị phải redeploy.

## Deploy và verify

1. Import repository; chọn project hiện hữu nếu đã có, không tạo bản trùng.
2. Đặt Root Directory và environment variable như trên.
3. Deploy Production và ghi URL thật dạng `https://<project>.vercel.app`.
4. Xác minh HTTP 200 cho:

```text
/
/cafes/goc-nho-uit
/admin/login
```

5. Cập nhật Render `CORS_ORIGINS` bằng đúng origin Vercel, không có path/slash
   cuối, rồi redeploy backend.
6. Chạy `scripts/smoke-production.ps1` bằng hai URL public thật.

Tham khảo: [Vercel Vite](https://vercel.com/docs/frameworks/frontend/vite),
[Vercel rewrites](https://vercel.com/docs/routing/rewrites).
