# Open POI cafe ingestion

Batch job này thu thập **candidate chưa xác minh** tại TP.HCM từ Overture Maps
Places và OpenStreetMap qua Overpass. Job chạy local, không ghi bảng production
`cafes`, không gọi Google Maps/Google Places và không crawl mạng xã hội.

## Cài đặt

```powershell
cd C:\Users\Admin\Documents\CafeSearch
.\backend\.venv\Scripts\python.exe -m venv .venv-ingestion
.\.venv-ingestion\Scripts\python.exe -m pip install -r ingestion\requirements.txt
```

Máy hiện tại dùng Python 3.13 vì không có Python 3.12 trong `py -0p`; source code
vẫn tương thích Python 3.12+.

## Chạy

```powershell
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli crawl-hcm `
  --output data\exports\hcm_cafe_candidates.csv
```

Các command độc lập:

```powershell
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli crawl-overture
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli crawl-osm
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli normalize
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli deduplicate
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli export-csv
.\.venv-ingestion\Scripts\python.exe -m ingestion.cli report
```

`crawl-hcm` hỗ trợ `--refresh`, `--skip-overture`, `--skip-osm`,
`--min-confidence`, `--output` và `--dry-run`. Mặc định `--min-confidence=0`
nên CSV giữ cả high/manual/low confidence. Raw cache được tái sử dụng nếu không
có `--refresh`.

Đặt `OVERTURE_RELEASE=YYYY-MM-DD.N` để pin release; nếu không, connector đọc
`latest` từ STAC catalog chính thức. Overpass chạy tuần tự, tối đa ba lần thử,
exponential backoff và không retry lỗi 4xx không thể khắc phục.

## Test

```powershell
.\.venv-ingestion\Scripts\python.exe -m pytest ingestion\tests
```

Unit test không gọi Internet. Network test chỉ chạy khi:

```powershell
$env:RUN_INGESTION_NETWORK_TESTS = "1"
.\.venv-ingestion\Scripts\python.exe -m pytest ingestion\tests
```

Output crawl, Parquet, JSON và CSV được ignore Git. Giữ file local để review,
sửa `verification_status`/`verification_notes`, rồi mới xây workflow import
riêng sau khi được duyệt.
