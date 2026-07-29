from __future__ import annotations

from typing import Any

from ingestion.boundaries import Boundary
from ingestion.classification import classify
from ingestion.normalization.addresses import normalize_address
from ingestion.normalization.names import normalize_name
from ingestion.normalization.phones import normalize_phone
from ingestion.normalization.urls import normalize_url


def normalize_candidate(row: dict[str, Any], boundary: Boundary) -> dict[str, Any]:
    display, normalized, _ = normalize_name(row.get("canonical_name"))
    row["canonical_name"] = display
    row["normalized_name"] = normalized
    row["normalized_address"] = normalize_address(row.get("address"))
    row["phone"] = normalize_phone(row.get("phone"))
    for field in ("website", "facebook_url", "instagram_url"):
        row[field] = normalize_url(row.get(field))
    longitude, latitude = row.get("longitude"), row.get("latitude")
    row["inside_hcm_boundary"] = bool(
        longitude is not None
        and latitude is not None
        and boundary.contains(float(longitude), float(latitude))
    )
    row["boundary_method"] = boundary.method
    location = row.get("address") or row.get("district") or ""
    row["verification_search_text"] = " ".join(
        part for part in (display, location, "TP.HCM") if part
    )
    return classify(row)


def normalize_all(
    rows: list[dict[str, Any]], boundary: Boundary
) -> list[dict[str, Any]]:
    return [normalize_candidate(row, boundary) for row in rows]
