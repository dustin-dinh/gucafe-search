# Thiết kế deduplication

Candidate generation dùng grid tọa độ khoảng 0,001 độ và chỉ so sánh chín cell
lân cận. Vì vậy không có phép so sánh mọi record với mọi record.

Khoảng cách dùng Haversine theo mét. Mặc định không match nếu lớn hơn 100 m.
Điểm cơ sở:

```text
0.35 spatial
0.30 name similarity (RapidFuzz)
0.15 address similarity
0.10 phone match
0.10 website/social domain match
```

Khi một field ở cả hai record đều thiếu, trọng số field đó bị loại khỏi mẫu số
thay vì coi “cùng thiếu” là match. Tên chỉ dùng bản matching không dấu và giảm
trọng số từ generic; tên hiển thị/branch marker không bị xóa.

- `>= 0.90`: `auto_merged`.
- `0.72..0.8999`: một canonical candidate, `probable_duplicate`.
- `< 0.72`: giữ riêng.

Hai chi nhánh cùng thương hiệu cách hơn 100 m luôn giữ riêng. Merge giữ union
source IDs/names/URLs/raw evidence, chọn text đầy đủ có dấu, tọa độ từ nguồn có
confidence cao hơn và ghi `coordinate_source`, `merged_record_count`,
`duplicate_group_id`, `same_place_score`.
