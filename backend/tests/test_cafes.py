from fastapi.testclient import TestClient

from app.api.dependencies import get_mock_repository
from app.main import app

client = TestClient(app)


def test_list_cafes() -> None:
    response = client.get("/api/v1/cafes")
    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 12
    assert len(body["items"]) == 12


def test_search_cafes() -> None:
    response = client.get("/api/v1/cafes", params={"q": "UIT"})
    assert response.status_code == 200
    assert response.json()["total"] >= 1


def test_filter_cafes_by_vibe() -> None:
    response = client.get("/api/v1/cafes", params={"vibes": "study"})
    assert response.status_code == 200
    assert response.json()["items"]
    assert all("study" in cafe["vibes"] for cafe in response.json()["items"])


def test_filter_cafes_by_multiple_vibes_uses_or_semantics() -> None:
    response = client.get(
        "/api/v1/cafes",
        params={"vibes": "study,photography"},
    )
    assert response.status_code == 200
    assert response.json()["items"]
    assert all(
        {"study", "photography"}.intersection(cafe["vibes"])
        for cafe in response.json()["items"]
    )


def test_get_cafe() -> None:
    response = client.get("/api/v1/cafes/goc-nho-uit")
    assert response.status_code == 200
    assert response.json()["slug"] == "goc-nho-uit"


def test_missing_cafe_has_consistent_error() -> None:
    response = client.get("/api/v1/cafes/slug-khong-ton-tai")
    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "CAFE_NOT_FOUND",
            "message": "Không tìm thấy quán cafe.",
        }
    }


def test_mock_repository_is_reused_between_requests() -> None:
    assert get_mock_repository() is get_mock_repository()
