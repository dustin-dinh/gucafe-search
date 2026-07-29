# Thiết kế open POI ingestion

Pipeline chạy tuần tự:

```text
Boundary → Overture → OSM → Normalize → Classify → Deduplicate → CSV → Report
```

Đây là batch job local tách khỏi FastAPI/Docker production. Không có code ghi
vào database hoặc publish candidate. `crawl-hcm` cô lập lỗi theo nguồn: một
nguồn lỗi vẫn xuất partial CSV từ nguồn còn lại và report `PARTIAL`; cả hai
nguồn không chạy được thì report `READY_TO_CRAWL`.

Bounding box tải ban đầu là `(106.35, 10.35, 107.05, 11.20)`. Polygon hành
chính lấy một lần từ OpenStreetMap Nominatim, cache tại
`data/boundaries/ho_chi_minh_city.geojson`; nếu thất bại, pipeline dùng bbox và
ghi `boundary_method=bbox_fallback`. Candidate ngoài polygon vẫn được giữ với
`inside_hcm_boundary=false` để người review thấy evidence thay vì bị xóa âm
thầm.

Raw source và processed Parquet nằm trong `data/raw`/`data/processed`, đều
ignore Git. CSV dùng UTF-8 BOM, list nối bằng `|`, text xuống dòng được làm phẳng.
Không có Google Maps URL hoặc dữ liệu scrape từ Google.
