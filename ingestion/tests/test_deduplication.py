from ingestion.matching.deduplicator import deduplicate
from ingestion.models import candidate


def _row(
    name: str,
    latitude: float,
    longitude: float,
    source: str,
    source_id: str,
    address: str = "12 Nguyễn Huệ, Quận 1",
) -> dict:
    return candidate(
        canonical_name=name,
        normalized_name=name.casefold(),
        address=address,
        normalized_address=address.casefold(),
        latitude=latitude,
        longitude=longitude,
        sources=[source],
        source_ids=[source_id],
        source_record_urls=[f"https://example.com/{source_id}"],
        source_attribution=source,
        _category_strength=1.0,
        _source_confidence=1.0,
        _source_names=[name],
    )


def test_osm_and_overture_same_place_are_merged() -> None:
    rows = deduplicate(
        [
            _row("Cafe May", 10.7769, 106.7009, "osm", "node/1"),
            _row("Cà phê Mây", 10.77691, 106.70091, "overture", "gers-1"),
        ]
    )
    assert len(rows) == 1
    assert rows[0]["source_count"] == 2
    assert rows[0]["dedup_status"] == "auto_merged"
    assert rows[0]["canonical_name"] == "Cà phê Mây"
    assert rows[0]["normalized_name"] == "ca phe may"
    assert rows[0]["alternate_names"] == ["Cafe May"]


def test_same_chain_different_branch_is_not_merged() -> None:
    rows = deduplicate(
        [
            _row("Highlands Coffee", 10.7769, 106.7009, "osm", "node/1"),
            _row("Highlands Coffee", 10.7869, 106.7009, "osm", "node/2"),
        ]
    )
    assert len(rows) == 2


def test_probable_duplicate_is_marked_for_review() -> None:
    rows = deduplicate(
        [
            _row("Cafe Mây", 10.7769, 106.7009, "osm", "node/1", ""),
            _row("Cafe Mây 2", 10.77735, 106.7009, "overture", "gers-1", ""),
        ]
    )
    assert len(rows) == 1
    assert rows[0]["dedup_status"] == "probable_duplicate"
