from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_admin_repository
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, hash_password
from app.main import app
from app.schemas.admin import StoredUser
from tests.fakes import FakeAdminRepository

CAFE = {
    "name": "Gu Cafe",
    "slug": "gu-cafe",
    "description": "Yên tĩnh",
    "address": "1 Võ Văn Ngân",
    "ward": "Linh Chiểu",
    "district": "Thủ Đức",
    "city": "TP. Hồ Chí Minh",
    "latitude": 10.85,
    "longitude": 106.77,
    "price_min": 25000,
    "price_max": 60000,
    "avg_rating": 4.5,
    "cover_image_url": "https://example.com/cafe.jpg",
    "google_maps_url": "https://maps.google.com",
    "status": "active",
    "last_verified_at": "2026-07-28T08:00:00Z",
}


@pytest.fixture
def admin_client() -> tuple[TestClient, FakeAdminRepository, dict[str, str]]:
    settings = Settings(jwt_secret="test-secret-that-is-long-enough-for-tests-only")
    user = StoredUser(
        id=uuid4(),
        full_name="Admin",
        email="admin@example.com",
        role="admin",
        is_active=True,
        password_hash=hash_password("correct-password"),
    )
    repository = FakeAdminRepository(user)
    token, _ = create_access_token(user.id, settings)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_admin_repository] = lambda: repository
    with TestClient(app) as client:
        yield client, repository, {"Authorization": f"Bearer {token}"}
    app.dependency_overrides.clear()


def test_cafe_crud_and_soft_delete(
    admin_client: tuple[TestClient, FakeAdminRepository, dict[str, str]],
) -> None:
    client, _, headers = admin_client
    assert client.get("/api/v1/admin/cafes").status_code == 401
    created = client.post("/api/v1/admin/cafes", json=CAFE, headers=headers)
    assert created.status_code == 201
    cafe_id = created.json()["id"]

    listed = client.get("/api/v1/admin/cafes", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert (
        client.get(f"/api/v1/admin/cafes/{cafe_id}", headers=headers).status_code == 200
    )

    updated = client.patch(
        f"/api/v1/admin/cafes/{cafe_id}",
        json={"name": "Gu Cafe Updated"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Gu Cafe Updated"

    hidden = client.delete(f"/api/v1/admin/cafes/{cafe_id}", headers=headers)
    assert hidden.status_code == 200
    assert hidden.json()["status"] == "hidden"


def test_create_validation_and_duplicate_slug(
    admin_client: tuple[TestClient, FakeAdminRepository, dict[str, str]],
) -> None:
    client, _, headers = admin_client
    assert (
        client.post("/api/v1/admin/cafes", json=CAFE, headers=headers).status_code
        == 201
    )
    duplicate = client.post("/api/v1/admin/cafes", json=CAFE, headers=headers)
    assert duplicate.status_code == 409
    invalid = client.post(
        "/api/v1/admin/cafes",
        json={**CAFE, "latitude": 100, "price_min": 10, "price_max": 5},
        headers=headers,
    )
    assert invalid.status_code == 422


def test_related_data_and_score_validation(
    admin_client: tuple[TestClient, FakeAdminRepository, dict[str, str]],
) -> None:
    client, repository, headers = admin_client
    cafe_id = client.post("/api/v1/admin/cafes", json=CAFE, headers=headers).json()[
        "id"
    ]
    image = client.post(
        f"/api/v1/admin/cafes/{cafe_id}/images",
        json={"image_url": "https://example.com/1.jpg", "is_cover": True},
        headers=headers,
    )
    assert image.status_code == 201
    assert (
        client.delete(
            f"/api/v1/admin/cafes/{cafe_id}/images/{image.json()['id']}",
            headers=headers,
        ).status_code
        == 204
    )

    social = client.post(
        f"/api/v1/admin/cafes/{cafe_id}/social-links",
        json={
            "platform": "instagram",
            "url": "https://instagram.com/gucafe",
            "is_official": True,
        },
        headers=headers,
    )
    assert social.status_code == 201

    hours = client.put(
        f"/api/v1/admin/cafes/{cafe_id}/opening-hours",
        json=[
            {
                "day_of_week": 0,
                "open_time": "07:00",
                "close_time": "01:00",
                "is_closed": False,
            }
        ],
        headers=headers,
    )
    assert hours.status_code == 200

    assignment = client.put(
        f"/api/v1/admin/cafes/{cafe_id}/amenities",
        json={
            "items": [
                {
                    "amenity_id": str(repository.amenities[0].id),
                    "available": True,
                    "notes": "Gần bàn",
                }
            ]
        },
        headers=headers,
    )
    assert assignment.status_code == 200

    vibes = client.put(
        f"/api/v1/admin/cafes/{cafe_id}/vibes",
        json={
            "items": [
                {
                    "vibe_tag_id": str(repository.vibes[0].id),
                    "score": 0.9,
                    "source": "admin",
                }
            ]
        },
        headers=headers,
    )
    assert vibes.status_code == 200
    invalid_score = client.put(
        f"/api/v1/admin/cafes/{cafe_id}/vibes",
        json={
            "items": [
                {
                    "vibe_tag_id": str(repository.vibes[0].id),
                    "score": 1.1,
                }
            ]
        },
        headers=headers,
    )
    assert invalid_score.status_code == 422


def test_import_dry_run_errors_and_atomic_conflict(
    admin_client: tuple[TestClient, FakeAdminRepository, dict[str, str]],
) -> None:
    client, _, headers = admin_client
    dry_run = client.post(
        "/api/v1/admin/cafes/import",
        json={"items": [CAFE, {**CAFE, "latitude": 999}], "dry_run": True},
        headers=headers,
    )
    assert dry_run.status_code == 200
    assert dry_run.json()["valid"] == 1
    assert dry_run.json()["invalid"] == 1
    assert dry_run.json()["imported"] == 0

    imported = client.post(
        "/api/v1/admin/cafes/import",
        json={"items": [CAFE], "dry_run": False},
        headers=headers,
    )
    assert imported.status_code == 200
    conflict = client.post(
        "/api/v1/admin/cafes/import",
        json={
            "items": [{**CAFE, "name": "Other"}, {**CAFE, "slug": "other"}],
            "dry_run": False,
        },
        headers=headers,
    )
    assert conflict.status_code == 409
