# Hướng dẫn review CSV candidate

Mở `data/exports/hcm_cafe_candidates.csv` bằng Excel. File có UTF-8 BOM nên tên
tiếng Việt hiển thị đúng. Bật filter và ưu tiên `classification_tier`, sau đó
kiểm tra các dòng `dedup_status=probable_duplicate`.

## Cột quyết định

- `classification_tier`: high confidence, manual review hoặc low confidence.
- `cafe_probability`: điểm rule-based 0..1 để xếp ưu tiên, không phải xác minh.
- `same_place_score`: mức giống record được merge/đánh dấu, 0..1.
- `dedup_status`: `unique`, `auto_merged` hoặc `probable_duplicate`.
- `source_count`: số nguồn mở xác nhận canonical record.
- `boundary_method`: `osm_admin_polygon` hoặc `bbox_fallback`.
- `verification_status`: trạng thái do người review nhập.
- `verification_notes`: bằng chứng/ghi chú thủ công.

## Cách review

1. Kiểm tra `canonical_name`, address, district và tọa độ theo
   `verification_search_text`; không dùng scraper.
2. Đọc `category_evidence`, `classification_reasons`, `sources` và
   `source_record_urls`.
3. Với probable duplicate, so sánh source IDs, tên, địa chỉ và khoảng cách.
4. Chỉ sửa `verification_status` và `verification_notes`; không sửa evidence
   nguồn nếu chưa có quy trình provenance.

Giá trị review cho phép: `approved`, `rejected`, `duplicate`,
`needs_more_info`, `closed`, `not_a_cafe`. Giá trị ban đầu là `pending`.

Không import vào bảng `cafes` trước khi review và có một workflow import riêng
với dry-run/idempotency.
