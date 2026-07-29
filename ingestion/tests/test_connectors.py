import os

import httpx
import pytest

from ingestion.connectors import osm_overpass
from ingestion.connectors.osm_overpass import build_query, parse_element
from ingestion.connectors.overture import resolve_schema_fields


def test_overture_new_schema_is_supported() -> None:
    fields = resolve_schema_fields({"id", "bbox", "basic_category", "taxonomy"})
    assert fields["category"] == ["basic_category", "taxonomy"]


def test_overture_legacy_categories_fallback_is_supported() -> None:
    fields = resolve_schema_fields({"id", "bbox", "categories"})
    assert fields["category"] == ["categories"]


@pytest.mark.parametrize(
    ("element_type", "coordinates"),
    [
        ("node", {"lat": 10.77, "lon": 106.70}),
        ("way", {"center": {"lat": 10.77, "lon": 106.70}}),
        ("relation", {"center": {"lat": 10.77, "lon": 106.70}}),
    ],
)
def test_overpass_node_way_relation(element_type, coordinates) -> None:
    row = parse_element(
        {
            "type": element_type,
            "id": 123,
            **coordinates,
            "tags": {"amenity": "cafe", "name": "Lặng"},
        }
    )
    assert row is not None
    assert row["latitude"] == 10.77
    assert row["source_ids"] == [f"{element_type}/123"]


def test_missing_fields_do_not_crash() -> None:
    assert parse_element({"type": "node", "id": 1, "tags": {}}) is None


def test_overpass_query_is_bounded_to_cafe_candidates() -> None:
    query = build_query()
    assert '["amenity"="cafe"]' in query
    assert '["shop"="coffee"]' in query
    assert 'nwr["amenity"="restaurant"]' in query
    assert 'nwr["amenity"="restaurant"](area.searchArea)' not in query


def test_overpass_does_not_retry_unrecoverable_4xx(monkeypatch) -> None:
    calls = 0

    def reject(*args, **kwargs):
        nonlocal calls
        calls += 1
        request = httpx.Request("POST", osm_overpass.OVERPASS_URL)
        return httpx.Response(400, request=request)

    monkeypatch.setattr(osm_overpass.httpx, "post", reject)
    with pytest.raises(RuntimeError, match="unrecoverable HTTP 400"):
        osm_overpass._request("[out:json];node(0,0,0,0);out;")
    assert calls == 1


@pytest.mark.skipif(
    os.getenv("RUN_INGESTION_NETWORK_TESTS") != "1",
    reason="set RUN_INGESTION_NETWORK_TESTS=1 to run network integration tests",
)
def test_network_gate_is_explicit() -> None:
    import httpx

    response = httpx.get("https://stac.overturemaps.org/catalog.json", timeout=30)
    assert response.status_code == 200
