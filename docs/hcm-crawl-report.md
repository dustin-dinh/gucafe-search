# Kết quả crawl TP.HCM 2026-07-29

Trạng thái crawl: `COMPLETED`. Đây là trạng thái hai connector đã chạy và CSV
đã tạo thật; candidate vẫn chưa được xác minh thủ công.

| Chỉ số | Kết quả |
|---|---:|
| Overture release | `2026-07-22.0` |
| Boundary | `osm_admin_polygon` |
| Raw Overture | 454.085 |
| Filtered Overture | 33.348 |
| Raw OSM | 2.214 |
| Filtered OSM | 2.213 |
| Combined trước dedup | 35.561 |
| Duplicate groups | 2.043 |
| Auto merges | 291 |
| Probable duplicates | 1.752 |
| Final candidates | 33.304 |
| High confidence | 2.283 |
| Manual review | 27.412 |
| Low confidence | 3.609 |
| Thiếu address | 1.009 |
| Thiếu district | 15.068 |
| Ngoài polygon | 4.412 |

File chính có 33.304 dòng, 40 cột, 24.583.630 byte, UTF-8 BOM, không có dòng
CSV hỏng hoặc text xuống dòng, và 33.304/33.304 record có tọa độ. Có 31.776
canonical row mang nguồn Overture, 2.139 mang nguồn OSM và 611 mang cả hai.

Không có benchmark coverage, nên không tuyên bố đạt 90%. Không có dữ liệu
Google Maps được scrape. Xem report máy sinh tại
`data/reports/hcm_cafe_crawl_summary.md` (local, ignore Git).
