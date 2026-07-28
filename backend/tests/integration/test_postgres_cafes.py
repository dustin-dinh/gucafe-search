import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.api.dependencies import get_repository
from app.db.session import normalize_database_url
from app.main import app
from app.repositories.cafe_repository import CafeRepository
from app.repositories.mock_cafe_repository import MockCafeRepository
from app.repositories.postgres_cafe_repository import PostgresCafeRepository
from app.schemas.cafe import CafeFilters

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "").strip()
WEEKDAYS = [str(day) for day in range(7)]

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not TEST_DATABASE_URL,
        reason="TEST_DATABASE_URL is not configured",
    ),
]


def expand_mock_hours(hours: dict[str, str]) -> dict[str, str]:
    if "Mỗi ngày" in hours:
        value = hours["Mỗi ngày"]
        if value == "Mở cửa 24 giờ":
            value = "00:00 - 23:59"
        return dict.fromkeys(WEEKDAYS, value)
    return {
        **dict.fromkeys(WEEKDAYS[:5], hours["Thứ 2 - Thứ 6"]),
        **dict.fromkeys(WEEKDAYS[5:], hours["Thứ 7 - Chủ nhật"]),
    }


@pytest.fixture
def client() -> Iterator[TestClient]:
    engine = create_engine(
        normalize_database_url(TEST_DATABASE_URL),
        pool_size=1,
        max_overflow=0,
        pool_pre_ping=True,
    )

    def repository_override() -> Iterator[CafeRepository]:
        with Session(engine) as session:
            yield PostgresCafeRepository(session)

    app.dependency_overrides[get_repository] = repository_override
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_postgres_list_has_unique_coordinates_and_total(client: TestClient) -> None:
    response = client.get("/api/v1/cafes")
    body = response.json()
    assert response.status_code == 200
    assert body["total"] >= 12
    assert body["total"] == len(body["items"])
    assert len({item["id"] for item in body["items"]}) == len(body["items"])
    assert all(item["latitude"] and item["longitude"] for item in body["items"])


def test_postgres_search(client: TestClient) -> None:
    body = client.get("/api/v1/cafes", params={"q": "UIT"}).json()
    assert body["total"] >= 1
    assert any("UIT" in item["name"] for item in body["items"])


def test_postgres_vibe_filter_uses_or_semantics(client: TestClient) -> None:
    body = client.get(
        "/api/v1/cafes",
        params={"vibes": "study,photography"},
    ).json()
    assert body["items"]
    assert all(
        {"study", "photography"}.intersection(item["vibes"]) for item in body["items"]
    )


def test_postgres_price_filter(client: TestClient) -> None:
    body = client.get("/api/v1/cafes", params={"max_price": 30000}).json()
    assert body["items"]
    assert all(item["price_min"] <= 30000 for item in body["items"])


def test_postgres_pagination_total_is_stable(client: TestClient) -> None:
    first = client.get("/api/v1/cafes", params={"limit": 5, "offset": 0}).json()
    second = client.get("/api/v1/cafes", params={"limit": 5, "offset": 5}).json()
    assert first["total"] == second["total"]
    assert not {item["id"] for item in first["items"]}.intersection(
        item["id"] for item in second["items"]
    )


def test_postgres_detail_is_complete(client: TestClient) -> None:
    response = client.get("/api/v1/cafes/goc-nho-uit")
    body = response.json()
    assert response.status_code == 200
    assert body["images"]
    assert body["vibes"]
    assert len(body["amenities"]) >= 2
    assert body["opening_hours"]


def test_postgres_missing_detail(client: TestClient) -> None:
    response = client.get("/api/v1/cafes/slug-khong-ton-tai")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CAFE_NOT_FOUND"


def test_postgres_seed_matches_mock_data(client: TestClient) -> None:
    mock_items, _ = MockCafeRepository().list(CafeFilters(limit=100))
    postgres_items = client.get("/api/v1/cafes", params={"limit": 100}).json()["items"]
    postgres_by_slug = {item["slug"]: item for item in postgres_items}

    assert set(postgres_by_slug) == {item.slug for item in mock_items}
    for mock in mock_items:
        postgres = postgres_by_slug[mock.slug]
        assert postgres["latitude"] == pytest.approx(mock.latitude)
        assert postgres["longitude"] == pytest.approx(mock.longitude)
        assert postgres["price_min"] == mock.price_min
        assert postgres["price_max"] == mock.price_max
        assert postgres["avg_rating"] == pytest.approx(mock.avg_rating)
        assert set(postgres["vibes"]) == set(mock.vibes)
        assert set(postgres["amenities"]) == set(mock.amenities)
        assert postgres["social_links"] == mock.social_links
        assert postgres["opening_hours"] == expand_mock_hours(mock.opening_hours)
