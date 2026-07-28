# GuCafe database

Schema hướng đến Supabase PostgreSQL + PostGIS. Chạy lần lượt:

```bash
psql "$DATABASE_URL" -f migrations/001_initial_schema.sql
psql "$DATABASE_URL" -f seeds/cafes.sample.sql
```

Seed là dữ liệu mô phỏng. `location` lưu theo thứ tự longitude, latitude và có
GIST index. V0.1 mặc định dùng JSON mock; PostgreSQL dành cho phase triển khai
dữ liệu tiếp theo.
