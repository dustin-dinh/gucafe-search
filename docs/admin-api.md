# Admin API

Base URL: `/api/v1`. Mọi endpoint `/admin/*` yêu cầu
`Authorization: Bearer <token>` và role `admin` đọc lại từ database.

## Authentication

| Method | Endpoint | Contract |
|---|---|---|
| POST | `/auth/admin/login` | Email/password → access token + user |
| GET | `/auth/admin/me` | Admin hiện tại |
| POST | `/auth/admin/logout` | 204; client xóa JWT, không server revocation |

Thiếu/sai/hết hạn token trả 401; user không active trả 401; role không phải
admin trả 403. Login sai không tiết lộ email có tồn tại hay không.

## Cafes

| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/admin/cafes?q=&status=&limit=&offset=` | Danh sách phân trang |
| POST | `/admin/cafes` | Tạo quán |
| GET | `/admin/cafes/{cafe_id}` | Chi tiết |
| PUT | `/admin/cafes/{cafe_id}` | Thay toàn bộ field editable |
| PATCH | `/admin/cafes/{cafe_id}` | Cập nhật một phần |
| DELETE | `/admin/cafes/{cafe_id}` | Soft delete thành `hidden` |
| POST | `/admin/cafes/import` | Import JSON dry-run hoặc atomic |

Validation: name/address/city bắt buộc; slug dạng URL-safe và unique; latitude
`-90..90`; longitude `-180..180`; giá không âm và max ≥ min; rating `0..5`;
status `draft|active|hidden|closed`; URL phải hợp lệ.

Import payload:

```json
{
  "dry_run": true,
  "items": [{ "name": "Gu Cafe", "slug": "gu-cafe" }]
}
```

Mỗi item dùng cùng schema create cafe. Mặc định tối đa 500 record. Dry-run không
ghi database. Có record validation lỗi thì không insert; lỗi unique trong lúc
insert rollback toàn transaction.

## Related data

| Method | Endpoint |
|---|---|
| GET/POST | `/admin/cafes/{id}/images` |
| PATCH/DELETE | `/admin/cafes/{id}/images/{image_id}` |
| GET/POST | `/admin/cafes/{id}/social-links` |
| PATCH/DELETE | `/admin/cafes/{id}/social-links/{social_id}` |
| PUT | `/admin/cafes/{id}/opening-hours` |
| GET/POST | `/admin/amenities` |
| PATCH | `/admin/amenities/{amenity_id}` |
| PUT | `/admin/cafes/{id}/amenities` |
| GET | `/admin/vibes` |
| PUT | `/admin/cafes/{id}/vibes` |

Opening hours cho phép `close_time < open_time` và hiểu là mở qua nửa đêm.
Ngày đóng phải có hai time là null. Platform social unique theo quán. Vibe score
trong `0..1`, source admin luôn là `admin`.
