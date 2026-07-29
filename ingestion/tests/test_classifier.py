from ingestion.classification import classify
from ingestion.models import candidate


def test_category_confirmed_name_without_cafe_is_kept() -> None:
    row = classify(
        candidate(
            canonical_name="Mây",
            _category_strength=1.0,
            _source_confidence=1.0,
            classification_reasons=["OSM amenity=cafe"],
        )
    )
    assert row["classification_tier"] == "manual_review"
    assert row["cafe_probability"] >= 0.6
    assert row["classification_reasons"] == ["OSM amenity=cafe"]


def test_classification_probability_is_bounded() -> None:
    row = classify(
        candidate(
            canonical_name="Cà phê đủ metadata",
            address="A",
            phone="+84123",
            website="https://example.com",
            opening_hours="Mo-Su",
            source_count=2,
            _category_strength=99,
            _source_confidence=99,
            _name_signal=99,
        )
    )
    assert 0 <= row["cafe_probability"] <= 1
    assert row["classification_tier"] == "high_confidence"
