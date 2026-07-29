# Cafe classification

Classifier là rule-based, không dùng model AI. Công thức tập trung trong
`ingestion/config.py`:

```text
45% category evidence
20% source confidence
15% name signal
10% multiple-source confirmation
10% metadata completeness
```

Category nguồn quyết định inclusion chính. Một quán tên `Mây`, `Nắng`, `Lặng`
vẫn được giữ nếu OSM/Overture xác nhận cafe; tên không phải điều kiện bắt buộc.
Category rộng chỉ vào Tier B/C khi có thêm tín hiệu từ tên/metadata.

- `>= 0.85`: `high_confidence`
- `0.60..0.8499`: `manual_review`
- `< 0.60`: `low_confidence`

Mặc định CSV giữ cả ba nhóm. `classification_reasons` chỉ ghi evidence đã có,
không tạo lý do giả. Probability là điểm ưu tiên review, không phải xác suất
thống kê hoặc xác minh quán đang hoạt động.
