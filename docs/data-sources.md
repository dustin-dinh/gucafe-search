# Nguồn dữ liệu ingestion

## Overture Maps Places

- Catalog/release: `https://stac.overturemaps.org/catalog.json`.
- GeoParquet chính thức:
  `s3://overturemaps-us-west-2/release/<release>/theme=places/type=place/*.parquet`.
- Connector dùng DuckDB `httpfs` + `spatial`, project/predicate pushdown theo
  bbox; không tải dataset toàn cầu.
- Schema được inspect trước query. Connector ưu tiên các field có thật theo thứ
  tự `basic_category`, `taxonomy`, `categories` và serialize được cả scalar,
  struct hoặc list.
- Source record lưu GERS ID, release, confidence và metadata thực tế; field
  thiếu để trống, không giả lập.

Tài liệu: [Overture DuckDB](https://docs.overturemaps.org/getting-data/duckdb/),
[Overture STAC](https://docs.overturemaps.org/blog/2026/02/11/stac/).

## OpenStreetMap / Overpass

Query tìm `amenity=cafe`, `shop=coffee`, `cuisine=coffee_shop`, `cafe=yes`,
tea/bakery có tín hiệu cafe và restaurant có name signal. Query hỗ trợ node,
way, relation; way/relation dùng center. Không lấy toàn bộ restaurant.

Policy: một request tại một thời điểm, custom User-Agent, timeout 300 giây,
cache JSON, tối đa ba lần thử với exponential backoff. Lỗi 4xx trừ 429 không
được retry. Link record trỏ tới `openstreetmap.org/<type>/<id>`.

Tài liệu: [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API),
[OSM copyright/attribution](https://www.openstreetmap.org/copyright).

Mọi output là candidate chưa xác minh. Pipeline không gọi Google Maps, Google
Places, TikTok, Facebook, Instagram hoặc website crawling diện rộng.
