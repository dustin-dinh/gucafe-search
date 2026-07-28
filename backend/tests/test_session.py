from app.db.session import normalize_database_url


def test_normalize_supabase_postgresql_url_for_psycopg() -> None:
    assert (
        normalize_database_url("postgresql://user:password@db.example.com/postgres")
        == "postgresql+psycopg://user:password@db.example.com/postgres"
    )


def test_normalize_legacy_postgres_url_for_psycopg() -> None:
    assert (
        normalize_database_url("postgres://user:password@db.example.com/postgres")
        == "postgresql+psycopg://user:password@db.example.com/postgres"
    )
