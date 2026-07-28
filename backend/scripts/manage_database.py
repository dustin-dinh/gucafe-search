from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "database" / "migrations"
SEED = ROOT / "database" / "seeds" / "cafes.sample.sql"
REQUIRED_TABLES = {
    "users",
    "cafes",
    "cafe_images",
    "cafe_social_links",
    "opening_hours",
    "amenities",
    "cafe_amenities",
    "vibe_tags",
    "cafe_vibe_scores",
    "reviews",
    "favorites",
    "reports",
    "schema_migrations",
    "admin_audit_log",
}


def database_url() -> str:
    value = os.getenv("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not set.")
    return value.replace("postgresql+psycopg://", "postgresql://", 1)


def connect() -> psycopg.Connection[tuple[object, ...]]:
    return psycopg.connect(database_url(), connect_timeout=10, autocommit=True)


def check() -> None:
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT PostGIS_Version()")
            postgis_version = cursor.fetchone()
            cursor.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                """
            )
            tables = {str(row[0]) for row in cursor.fetchall()}
    missing = REQUIRED_TABLES - tables
    if missing:
        raise RuntimeError(f"Missing tables: {', '.join(sorted(missing))}")
    print(f"PASS connection; PostGIS {postgis_version[0]}")
    print(f"PASS required tables ({len(REQUIRED_TABLES)})")


def checksum(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_tracking(connection: psycopg.Connection[tuple[object, ...]]) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version VARCHAR(20) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            checksum CHAR(64) NOT NULL,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )


def apply_migrations() -> None:
    paths = sorted(MIGRATIONS.glob("*.sql"))
    with connect() as connection:
        ensure_tracking(connection)
        for path in paths:
            version = path.stem.split("_", 1)[0]
            digest = checksum(path)
            row = connection.execute(
                "SELECT checksum FROM schema_migrations WHERE version = %s",
                (version,),
            ).fetchone()
            if row:
                if row[0] != digest:
                    raise RuntimeError(
                        f"Migration {version} checksum changed after application."
                    )
                print(f"SKIP migration {version}: already applied")
                continue
            if version == "001":
                exists = connection.execute(
                    "SELECT to_regclass('public.users') IS NOT NULL"
                ).fetchone()
                if exists and exists[0]:
                    connection.execute(
                        """
                        INSERT INTO schema_migrations (version, name, checksum)
                        VALUES (%s, %s, %s)
                        """,
                        (version, path.name, digest),
                    )
                    print("PASS migration 001: recorded existing schema")
                    continue
            connection.execute(path.read_text(encoding="utf-8"))
            connection.execute(
                """
                INSERT INTO schema_migrations (version, name, checksum)
                VALUES (%s, %s, %s)
                """,
                (version, path.name, digest),
            )
            print(f"PASS migration {version}: {path.relative_to(ROOT)}")


def run_sql(path: Path, label: str) -> None:
    with connect() as connection:
        connection.execute(path.read_text(encoding="utf-8"))
    print(f"PASS {label}: {path.relative_to(ROOT)}")


def smoke_test() -> None:
    checks = {
        "at least 12 cafes": "SELECT count(*) >= 12 FROM cafes",
        "four required vibes": """
            SELECT count(DISTINCT code) = 4
            FROM vibe_tags
            WHERE code IN ('study','drink_quality','photography','affordable')
        """,
        "image for every cafe": """
            SELECT count(DISTINCT cafe_id) = (SELECT count(*) FROM cafes)
            FROM cafe_images
        """,
        "opening hours for every cafe": """
            SELECT count(DISTINCT cafe_id) = (SELECT count(*) FROM cafes)
            FROM opening_hours
        """,
        "two amenities per cafe": """
            SELECT COALESCE(min(item_count), 0) >= 2
            FROM (
                SELECT c.cafe_id, count(ca.amenity_id) AS item_count
                FROM cafes c
                LEFT JOIN cafe_amenities ca
                    ON ca.cafe_id = c.cafe_id AND ca.available
                GROUP BY c.cafe_id
            ) counts
        """,
        "vibe for every cafe": """
            SELECT count(DISTINCT cafe_id) = (SELECT count(*) FROM cafes)
            FROM cafe_vibe_scores
        """,
        "valid locations": """
            SELECT count(*) = 0
            FROM cafes
            WHERE location IS NULL
               OR ST_Y(location::geometry) NOT BETWEEN -90 AND 90
               OR ST_X(location::geometry) NOT BETWEEN -180 AND 180
        """,
        "PostGIS distance query": """
            SELECT count(*) >= 12
            FROM cafes
            WHERE ST_DWithin(
                location,
                ST_SetSRID(ST_MakePoint(106.77, 10.855), 4326)::geography,
                50000
            )
        """,
        "no orphan relationships": """
            SELECT (
                (SELECT count(*) FROM cafe_images ci
                 LEFT JOIN cafes c ON c.cafe_id = ci.cafe_id
                 WHERE c.cafe_id IS NULL)
              + (SELECT count(*) FROM opening_hours oh
                 LEFT JOIN cafes c ON c.cafe_id = oh.cafe_id
                 WHERE c.cafe_id IS NULL)
              + (SELECT count(*) FROM cafe_amenities ca
                 LEFT JOIN cafes c ON c.cafe_id = ca.cafe_id
                 LEFT JOIN amenities a ON a.amenity_id = ca.amenity_id
                 WHERE c.cafe_id IS NULL OR a.amenity_id IS NULL)
              + (SELECT count(*) FROM cafe_vibe_scores cvs
                 LEFT JOIN cafes c ON c.cafe_id = cvs.cafe_id
                 LEFT JOIN vibe_tags v ON v.vibe_tag_id = cvs.vibe_tag_id
                 WHERE c.cafe_id IS NULL OR v.vibe_tag_id IS NULL)
            ) = 0
        """,
    }
    with connect() as connection:
        with connection.cursor() as cursor:
            for label, query in checks.items():
                cursor.execute(query)
                result = cursor.fetchone()
                if not result or result[0] is not True:
                    raise RuntimeError(f"Smoke check failed: {label}")
                print(f"PASS {label}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage the GuCafe staging database.")
    parser.add_argument(
        "action",
        choices=("check", "migrate", "seed", "smoke-test"),
    )
    args = parser.parse_args()
    url_status = "present" if os.getenv("DATABASE_URL") else "missing"
    print(f"DATABASE_URL: {url_status}")
    try:
        if args.action == "check":
            check()
        elif args.action == "migrate":
            apply_migrations()
        elif args.action == "seed":
            run_sql(SEED, "seed")
        else:
            smoke_test()
    except (OSError, RuntimeError, psycopg.Error) as error:
        if isinstance(error, psycopg.Error):
            detail = error.diag.message_primary or error.__class__.__name__
            message = f"ERROR: database operation failed ({detail})."
        elif isinstance(error, RuntimeError):
            message = f"ERROR: {error}"
        else:
            message = "ERROR: local file operation failed."
        print(message)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
