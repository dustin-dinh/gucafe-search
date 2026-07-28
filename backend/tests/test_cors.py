from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_allowed_origin_get_response() -> None:
    response = client.get(
        "/api/v1/cafes",
        headers={"Origin": "http://localhost:5173"},
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-credentials" not in response.headers


def test_disallowed_origin_get_response() -> None:
    response = client.get(
        "/api/v1/cafes",
        headers={"Origin": "https://untrusted.example"},
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers


def test_allowed_origin_preflight() -> None:
    response = client.options(
        "/api/v1/cafes",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "GET" in response.headers["access-control-allow-methods"]


def test_disallowed_origin_preflight() -> None:
    response = client.options(
        "/api/v1/cafes",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_authorization_header_preflight() -> None:
    response = client.options(
        "/api/v1/admin/cafes",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization",
        },
    )
    assert response.status_code == 200
    assert "authorization" in response.headers["access-control-allow-headers"].lower()
