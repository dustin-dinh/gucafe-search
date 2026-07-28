# Admin Guide

## Chuẩn bị

1. Chạy migration 001 và 002 bằng `scripts/database.ps1 migrate`.
2. Đặt `DATABASE_URL` và `JWT_SECRET`; không commit `.env`.
3. Tạo admin:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts/create_admin.py `
  --email admin@example.com `
  --name "GuCafe Admin"
```

Password được hỏi ẩn và phải có ít nhất 12 ký tự. Dùng `--update-password` để
đổi password của email đã tồn tại.

## Sử dụng

- `/admin/login`: đăng nhập.
- `/admin/cafes`: search/filter/list, tạo quán hoặc ẩn quán.
- `/admin/cafes/new`: tạo quán.
- `/admin/cafes/{id}/edit`: sửa thông tin chung.
- `/admin/cafes/{id}`: ảnh, social links, giờ mở cửa, tiện ích và điểm gu.

Token chỉ tồn tại trong tab hiện tại qua `sessionStorage`. Khi API trả 401,
frontend xóa token và chuyển về login. DELETE quán không xóa vật lý mà đổi
status thành `hidden`.

## Import

Gọi `POST /api/v1/admin/cafes/import` với JSON. Luôn chạy `dry_run: true` trước,
sửa toàn bộ lỗi theo index rồi mới gửi `dry_run: false`.
