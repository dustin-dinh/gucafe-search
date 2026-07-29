from __future__ import annotations

from collections import defaultdict
from typing import Any
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5

from rapidfuzz.fuzz import ratio

from ingestion.classification import classify
from ingestion.config import (
    AUTO_MERGE_MIN,
    MATCH_WEIGHTS,
    MAX_DEFAULT_MATCH_METERS,
    POSSIBLE_SAME_PLACE_METERS,
    PROBABLE_DUPLICATE_MIN,
    VERY_CLOSE_METERS,
)
from ingestion.matching.geo import distance_meters
from ingestion.normalization.addresses import normalize_address
from ingestion.normalization.names import normalize_name


def _domain(value: str) -> str:
    return (urlsplit(value).hostname or "").removeprefix("www.").casefold()


def _spatial_score(distance: float) -> float:
    if distance <= VERY_CLOSE_METERS:
        return 1.0
    if distance <= POSSIBLE_SAME_PLACE_METERS:
        return 1.0 - 0.3 * (
            (distance - VERY_CLOSE_METERS)
            / (POSSIBLE_SAME_PLACE_METERS - VERY_CLOSE_METERS)
        )
    if distance <= MAX_DEFAULT_MATCH_METERS:
        return 0.7 - 0.5 * (
            (distance - POSSIBLE_SAME_PLACE_METERS)
            / (MAX_DEFAULT_MATCH_METERS - POSSIBLE_SAME_PLACE_METERS)
        )
    return 0.0


def same_place_score(left: dict[str, Any], right: dict[str, Any]) -> float:
    if None in (
        left.get("latitude"),
        left.get("longitude"),
        right.get("latitude"),
        right.get("longitude"),
    ):
        return 0.0
    distance = distance_meters(
        float(left["latitude"]),
        float(left["longitude"]),
        float(right["latitude"]),
        float(right["longitude"]),
    )
    if distance > MAX_DEFAULT_MATCH_METERS:
        return 0.0
    _, left_name, left_reduced = normalize_name(left.get("canonical_name"))
    _, right_name, right_reduced = normalize_name(right.get("canonical_name"))
    name_a = left_reduced or left_name
    name_b = right_reduced or right_name
    phone_a, phone_b = left.get("phone", ""), right.get("phone", "")
    domains_a = {
        _domain(value)
        for value in (
            left.get("website", ""),
            left.get("facebook_url", ""),
            left.get("instagram_url", ""),
        )
        if value
    }
    domains_b = {
        _domain(value)
        for value in (
            right.get("website", ""),
            right.get("facebook_url", ""),
            right.get("instagram_url", ""),
        )
        if value
    }
    if (
        not (name_a and name_b)
        and not (phone_a and phone_b)
        and not (domains_a and domains_b)
    ):
        return 0.0
    components = {
        "spatial": _spatial_score(distance),
        "name": ratio(name_a, name_b) / 100 if name_a and name_b else None,
        "address": (
            ratio(left["normalized_address"], right["normalized_address"]) / 100
            if left.get("normalized_address") and right.get("normalized_address")
            else None
        ),
        "phone": float(phone_a == phone_b) if phone_a and phone_b else None,
        "website_or_social": (
            float(bool(domains_a & domains_b)) if domains_a and domains_b else None
        ),
    }
    available_weight = sum(
        MATCH_WEIGHTS[key] for key, value in components.items() if value is not None
    )
    if not available_weight:
        return 0.0
    return round(
        sum(
            MATCH_WEIGHTS[key] * float(value)
            for key, value in components.items()
            if value is not None
        )
        / available_weight,
        4,
    )


def _unique(*values: list[Any]) -> list[Any]:
    return list(dict.fromkeys(item for value in values for item in value if item))


def _better_text(first: str, second: str) -> str:
    if not first:
        return second
    if not second:
        return first
    accented_first = any(ord(char) > 127 for char in first)
    accented_second = any(ord(char) > 127 for char in second)
    if accented_first != accented_second:
        return first if accented_first else second
    return max((first, second), key=len)


def _merge(left: dict[str, Any], right: dict[str, Any], score: float) -> dict[str, Any]:
    for field in (
        "alternate_names",
        "classification_reasons",
        "category_evidence",
        "sources",
        "source_ids",
        "source_record_urls",
        "_source_names",
        "_raw_evidence",
    ):
        left[field] = _unique(left.get(field, []), right.get(field, []))
    if len(left["sources"]) > 1:
        left["classification_reasons"] = _unique(
            left["classification_reasons"], ["Hai nguồn cùng xác nhận"]
        )
    left["canonical_name"] = _better_text(
        left.get("canonical_name", ""), right.get("canonical_name", "")
    )
    left["address"] = _better_text(left.get("address", ""), right.get("address", ""))
    display_name, normalized_name, _ = normalize_name(left["canonical_name"])
    left["canonical_name"] = display_name
    left["normalized_name"] = normalized_name
    left["normalized_address"] = normalize_address(left["address"])
    left["alternate_names"] = [
        name
        for name in _unique(left["alternate_names"], left["_source_names"])
        if name != display_name
    ]
    for field in (
        "ward",
        "district",
        "city",
        "brand",
        "phone",
        "website",
        "facebook_url",
        "instagram_url",
        "opening_hours",
        "overture_release",
    ):
        left[field] = left.get(field) or right.get(field)
    if right.get("overture_confidence") is not None:
        left["overture_confidence"] = max(
            float(left.get("overture_confidence") or 0.0),
            float(right["overture_confidence"]),
        )
    if float(right.get("_source_confidence", 0.0)) > float(
        left.get("_source_confidence", 0.0)
    ):
        left["latitude"] = right["latitude"]
        left["longitude"] = right["longitude"]
        left["coordinate_source"] = right.get("coordinate_source", "")
    left["_source_confidence"] = max(
        float(left.get("_source_confidence", 0.0)),
        float(right.get("_source_confidence", 0.0)),
    )
    left["_category_strength"] = max(
        float(left.get("_category_strength", 0.0)),
        float(right.get("_category_strength", 0.0)),
    )
    left["_name_signal"] = max(
        float(left.get("_name_signal", 0.0)), float(right.get("_name_signal", 0.0))
    )
    left["source_count"] = len(left["sources"])
    left["merged_record_count"] = int(left.get("merged_record_count", 1)) + int(
        right.get("merged_record_count", 1)
    )
    left["same_place_score"] = max(float(left.get("same_place_score", 0.0)), score)
    left["dedup_status"] = (
        "auto_merged" if score >= AUTO_MERGE_MIN else "probable_duplicate"
    )
    group_key = "|".join(sorted(left["source_ids"]))
    left["duplicate_group_id"] = str(uuid5(NAMESPACE_URL, group_key))
    left["source_attribution"] = " | ".join(
        dict.fromkeys(
            item
            for item in (
                left.get("source_attribution", ""),
                right.get("source_attribution", ""),
            )
            if item
        )
    )
    location = left.get("address") or left.get("district") or ""
    left["verification_search_text"] = " ".join(
        part for part in (display_name, location, "TP.HCM") if part
    )
    return classify(left)


def _cell(row: dict[str, Any]) -> tuple[int, int]:
    return (
        int(float(row["latitude"]) * 1000),
        int(float(row["longitude"]) * 1000),
    )


def deduplicate(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    canonical: list[dict[str, Any]] = []
    for row in rows:
        if row.get("latitude") is None or row.get("longitude") is None:
            canonical.append(row)
            continue
        cell = _cell(row)
        candidate_indexes = {
            index
            for lat_offset in (-1, 0, 1)
            for lon_offset in (-1, 0, 1)
            for index in buckets.get((cell[0] + lat_offset, cell[1] + lon_offset), [])
        }
        best_index = -1
        best_score = 0.0
        for index in candidate_indexes:
            score = same_place_score(canonical[index], row)
            if score > best_score:
                best_index, best_score = index, score
        if best_score >= PROBABLE_DUPLICATE_MIN:
            canonical[best_index] = _merge(canonical[best_index], row, best_score)
            buckets[cell].append(best_index)
        else:
            canonical.append(row)
            buckets[cell].append(len(canonical) - 1)
    return canonical
