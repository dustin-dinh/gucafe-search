from __future__ import annotations

from typing import Any

from ingestion.config import (
    CLASSIFICATION_WEIGHTS,
    HIGH_CONFIDENCE_MIN,
    MANUAL_REVIEW_MIN,
    NAME_SIGNALS,
)
from ingestion.normalization.names import without_accents


def classify(row: dict[str, Any]) -> dict[str, Any]:
    name = without_accents(str(row.get("canonical_name", ""))).casefold()
    name_signal = float(
        row.get("_name_signal", any(signal in name for signal in NAME_SIGNALS))
    )
    completeness = (
        sum(
            bool(row.get(field))
            for field in ("address", "phone", "website", "opening_hours")
        )
        / 4
    )
    values = {
        "category": float(row.get("_category_strength", 0.0)),
        "source_confidence": float(row.get("_source_confidence", 0.0)),
        "name": name_signal,
        "multiple_sources": 1.0 if int(row.get("source_count", 1)) > 1 else 0.0,
        "metadata": completeness,
    }
    probability = round(
        min(
            1.0,
            max(
                0.0,
                sum(
                    CLASSIFICATION_WEIGHTS[key] * value for key, value in values.items()
                ),
            ),
        ),
        4,
    )
    row["cafe_probability"] = probability
    if probability >= HIGH_CONFIDENCE_MIN:
        row["classification_tier"] = "high_confidence"
    elif probability >= MANUAL_REVIEW_MIN:
        row["classification_tier"] = "manual_review"
    else:
        row["classification_tier"] = "low_confidence"
    return row
