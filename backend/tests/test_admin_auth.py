from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_admin_repository
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, hash_password
from app.main import app
from app.schemas.admin import StoredUser
from tests.fakes import FakeAdminRepository

TEST_SECRET = "test-secret-that-is-long-enough-for-tests-only"


@pytest.fixture
def auth_client() -> tuple[TestClient, FakeAdminRepository, Settings]:
    settings = Settings(jwt_secret=TEST_SECRET)
    user = StoredUser(
        id=uuid4(),
        full_name="GuCafe Admin",
        email="admin@example.com",
        role="admin",
        is_active=True,
        password_hash=hash_password("correct-password"),
    )
    repository = FakeAdminRepository(user)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_admin_repository] = lambda: repository
    with TestClient(app) as client:
        yield client, repository, settings
    app.dependency_overrides.clear()


def test_admin_login_and_me(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
) -> None:
    client, repository, _ = auth_client
    response = client.post(
        "/api/v1/auth/admin/login",
        json={"email": "admin@example.com", "password": "correct-password"},
    )
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    assert "password_hash" not in response.text
    assert repository.login_recorded

    me = client.get(
        "/api/v1/auth/admin/me",
        headers={"Authorization": f"Bearer {response.json()['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "admin@example.com"


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("missing@example.com", "correct-password"),
        ("admin@example.com", "wrong-password"),
    ],
)
def test_login_rejects_bad_credentials(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
    email: str,
    password: str,
) -> None:
    client, _, _ = auth_client
    response = client.post(
        "/api/v1/auth/admin/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 401


def test_login_rejects_customer(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
) -> None:
    client, repository, _ = auth_client
    repository.user.role = "user"
    response = client.post(
        "/api/v1/auth/admin/login",
        json={"email": repository.user.email, "password": "correct-password"},
    )
    assert response.status_code == 403


def test_protected_routes_reject_missing_and_invalid_token(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
) -> None:
    client, _, _ = auth_client
    assert client.get("/api/v1/auth/admin/me").status_code == 401
    response = client.get(
        "/api/v1/auth/admin/me",
        headers={"Authorization": "Bearer invalid"},
    )
    assert response.status_code == 401


def test_expired_token_is_rejected(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
) -> None:
    client, repository, settings = auth_client
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": str(repository.user.id),
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )
    response = client.get(
        "/api/v1/auth/admin/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_inactive_user_and_logout_contract(
    auth_client: tuple[TestClient, FakeAdminRepository, Settings],
) -> None:
    client, repository, settings = auth_client
    token, _ = create_access_token(repository.user.id, settings)
    repository.user.is_active = False
    response = client.get(
        "/api/v1/auth/admin/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
    repository.user.is_active = True
    logout = client.post(
        "/api/v1/auth/admin/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout.status_code == 204
