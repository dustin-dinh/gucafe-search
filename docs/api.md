# GuCafe API V0.1

Base URL local: `http://localhost:8000`.

## Health

`GET /health` và `GET /api/v1/health`

```json
{
  "status": "ok",
  "service": "gucafe-api",
  "version": "0.1.0",
  "data_source": "mock"
}
```

## Danh sách quán

`GET /api/v1/cafes`

| Query | Kiểu | Ý nghĩa |
|---|---|---|
| `q` | string | Tên hoặc địa chỉ |
| `vibes` | CSV | Ví dụ `study,affordable` |
| `min_rating` | number 0–5 | Rating tối thiểu |
| `max_price` | integer | Giá tối đa theo VND |
| `district` | string | Quận/thành phố trực thuộc |
| `limit` | integer 1–100 | Mặc định 20 |
| `offset` | integer ≥ 0 | Mặc định 0 |

Ví dụ:

```http
GET /api/v1/cafes?q=uit&vibes=study,affordable&max_price=50000
```

```json
{
  "items": [],
  "total": 0,
  "limit": 20,
  "offset": 0
}
```

Với nhiều vibe, API dùng OR semantics: cafe chỉ cần khớp ít nhất một vibe.
Các cafe khớp nhiều vibe hơn được ưu tiên trước, sau đó mới theo rating.

## Chi tiết

`GET /api/v1/cafes/{slug}` trả một object cafe. Khi không tồn tại:

```json
{
  "error": {
    "code": "CAFE_NOT_FOUND",
    "message": "Không tìm thấy quán cafe."
  }
}
```

HTTP status là `404`.
