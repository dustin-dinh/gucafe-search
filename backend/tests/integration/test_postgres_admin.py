import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.core.config import Settings, get_settings
from app.core.security import hash_password
from app.db.session import normalize_database_url
from app.main import app

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "").strip()

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not TEST_DATABASE_URL,
        reason="TEST_DATABASE_URL is not configured",
    ),
]


def test_postgres_admin_login_create_and_hide() -> None:
    engine = create_engine(normalize_database_url(TEST_DATABASE_URL))
    user_id = uuid4()
    suffix = uuid4().hex
    email = f"admin-{suffix}@example.com"
    slug = f"integration-{suffix}"
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO users (
                    user_id, full_name, email, password_hash, role, is_active
                ) VALUES (
                    :user_id, 'Integration Admin', :email, :password_hash,
                    'admin', true
                )
                """
            ),
            {
                "user_id": user_id,
                "email": email,
                "password_hash": hash_password("integration-password"),
            },
        )

    settings = Settings(
        database_url=TEST_DATABASE_URL,
        jwt_secret="integration-secret-for-local-test-database-only",
    )
    app.dependency_overrides[get_settings] = lambda: settings
    cafe_id = None
    try:
        with TestClient(app) as client:
            login = client.post(
                "/api/v1/auth/admin/login",
                json={"email": email, "password": "integration-password"},
            )
            assert login.status_code == 200
            headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
            created = client.post(
                "/api/v1/admin/cafes",
                headers=headers,
                json={
                    "name": "Integration Cafe",
                    "slug": slug,
                    "address": "1 Test Street",
                    "city": "TP. Hồ Chí Minh",
                    "latitude": 10.85,
                    "longitude": 106.77,
                    "price_min": 20000,
                    "price_max": 50000,
                    "avg_rating": 4.2,
                    "status": "draft",
                },
            )
            assert created.status_code == 201
            cafe_id = created.json()["id"]
            hidden = client.delete(f"/api/v1/admin/cafes/{cafe_id}", headers=headers)
            assert hidden.status_code == 200
            assert hidden.json()["status"] == "hidden"
    finally:
        app.dependency_overrides.clear()
        with engine.begin() as connection:
            if cafe_id:
                connection.execute(
                    text("DELETE FROM admin_audit_log WHERE entity_id=:cafe_id"),
                    {"cafe_id": cafe_id},
                )
                connection.execute(
                    text("DELETE FROM cafes WHERE cafe_id=:cafe_id"),
                    {"cafe_id": cafe_id},
                )
            connection.execute(
                text("DELETE FROM users WHERE user_id=:user_id"),
                {"user_id": user_id},
            )
        engine.dispose()
