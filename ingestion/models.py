from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import pyarrow as pa
import pyarrow.parquet as pq

FINAL_COLUMNS = [
    "candidate_id",
    "canonical_name",
    "normalized_name",
    "alternate_names",
    "classification_tier",
    "cafe_probability",
    "classification_reasons",
    "address",
    "normalized_address",
    "ward",
    "district",
    "city",
    "latitude",
    "longitude",
    "inside_hcm_boundary",
    "boundary_method",
    "primary_category",
    "category_evidence",
    "brand",
    "phone",
    "website",
    "facebook_url",
    "instagram_url",
    "opening_hours",
    "source_count",
    "sources",
    "source_ids",
    "source_record_urls",
    "overture_confidence",
    "overture_release",
    "merged_record_count",
    "duplicate_group_id",
    "dedup_status",
    "same_place_score",
    "coordinate_source",
    "verification_status",
    "verification_notes",
    "verification_search_text",
    "crawled_at",
    "source_attribution",
]

LIST_FIELDS = {
    "alternate_names",
    "classification_reasons",
    "category_evidence",
    "sources",
    "source_ids",
    "source_record_urls",
}

INTERNAL_DEFAULTS: dict[str, Any] = {
    "_category_strength": 0.0,
    "_source_confidence": 0.0,
    "_name_signal": 0.0,
    "_source_names": [],
    "_raw_evidence": [],
}


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def candidate(**values: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "candidate_id": str(uuid4()),
        "canonical_name": "",
        "normalized_name": "",
        "alternate_names": [],
        "classification_tier": "low_confidence",
        "cafe_probability": 0.0,
        "classification_reasons": [],
        "address": "",
        "normalized_address": "",
        "ward": "",
        "district": "",
        "city": "Hồ Chí Minh",
        "latitude": None,
        "longitude": None,
        "inside_hcm_boundary": False,
        "boundary_method": "bbox_fallback",
        "primary_category": "",
        "category_evidence": [],
        "brand": "",
        "phone": "",
        "website": "",
        "facebook_url": "",
        "instagram_url": "",
        "opening_hours": "",
        "source_count": 1,
        "sources": [],
        "source_ids": [],
        "source_record_urls": [],
        "overture_confidence": None,
        "overture_release": "",
        "merged_record_count": 1,
        "duplicate_group_id": "",
        "dedup_status": "unique",
        "same_place_score": 0.0,
        "coordinate_source": "",
        "verification_status": "pending",
        "verification_notes": "",
        "verification_search_text": "",
        "crawled_at": utc_now(),
        "source_attribution": "",
        **{
            key: list(value) if isinstance(value, list) else value
            for key, value in INTERNAL_DEFAULTS.items()
        },
    }
    row.update(values)
    return row


def write_parquet(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        pq.write_table(pa.table({"candidate_id": pa.array([], type=pa.string())}), path)
        return
    pq.write_table(pa.Table.from_pylist(rows), path, compression="zstd")


def read_parquet(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = pq.read_table(path).to_pylist()
    return [candidate(**row) for row in rows]
