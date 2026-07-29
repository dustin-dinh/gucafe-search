from __future__ import annotations

import json
import time
from typing import Any

import httpx

from ingestion.config import (
    HCM_BBOX,
    HTTP_TIMEOUT_SECONDS,
    LIKELY_CATEGORY_SIGNALS,
    MAX_REQUEST_ATTEMPTS,
    NAME_SIGNALS,
    OSM_PROCESSED_FILE,
    OSM_RAW_FILE,
    OVERPASS_URL,
    RAW_CACHE_MAX_AGE_HOURS,
    RETRY_BASE_SECONDS,
    SOURCE_ATTRIBUTIONS,
    USER_AGENT,
)
from ingestion.models import candidate, write_parquet
from ingestion.normalization.names import normalize_name, without_accents
from ingestion.normalization.phones import normalize_phone
from ingestion.normalization.urls import split_social_urls


def build_query(use_admin_area: bool = True) -> str:
    scope = (
        "(area.searchArea)"
        if use_admin_area
        else f"({HCM_BBOX[1]},{HCM_BBOX[0]},{HCM_BBOX[3]},{HCM_BBOX[2]})"
    )
    area = (
        'area["boundary"="administrative"]["ISO3166-2"="VN-SG"]->.searchArea;'
        if use_admin_area
        else ""
    )
    return f"""
[out:json][timeout:240];
{area}
(
  nwr["amenity"="cafe"]{scope};
  nwr["shop"="coffee"]{scope};
  nwr["cuisine"="coffee_shop"]{scope};
  nwr["cafe"="yes"]{scope};
  nwr["shop"="tea"]{scope};
  nwr["shop"="bakery"]["cafe"="yes"]{scope};
  nwr["amenity"="restaurant"]["name"~"cafe|coffee|cà phê",i]{scope};
);
out center tags;
""".strip()


def _request(query: str) -> dict[str, Any]:
    headers = {
        "User-Agent": USER_AGENT,
        "Referer": "https://github.com/dustin-dinh/gucafe-search",
    }
    last_error: Exception | None = None
    for attempt in range(MAX_REQUEST_ATTEMPTS):
        try:
            response = httpx.post(
                OVERPASS_URL,
                data={"data": query},
                headers=headers,
                timeout=HTTP_TIMEOUT_SECONDS,
                follow_redirects=True,
            )
            if 400 <= response.status_code < 500 and response.status_code != 429:
                response.raise_for_status()
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as error:
            if (
                400 <= error.response.status_code < 500
                and error.response.status_code != 429
            ):
                raise RuntimeError(
                    f"Overpass returned unrecoverable HTTP {error.response.status_code}"
                ) from error
            last_error = error
            if attempt + 1 >= MAX_REQUEST_ATTEMPTS:
                break
            time.sleep(RETRY_BASE_SECONDS * (2**attempt))
        except (httpx.HTTPError, json.JSONDecodeError) as error:
            last_error = error
            if attempt + 1 >= MAX_REQUEST_ATTEMPTS:
                break
            time.sleep(RETRY_BASE_SECONDS * (2**attempt))
    raise RuntimeError(
        f"Overpass failed after {MAX_REQUEST_ATTEMPTS} attempts"
    ) from last_error


def _coordinates(element: dict[str, Any]) -> tuple[float | None, float | None]:
    if element.get("type") == "node":
        return element.get("lat"), element.get("lon")
    center = element.get("center") or {}
    return center.get("lat"), center.get("lon")


def _category(tags: dict[str, str], name: str) -> tuple[float, str, list[str]]:
    exact = [
        (key, value)
        for key, value in (
            ("amenity", tags.get("amenity")),
            ("shop", tags.get("shop")),
            ("cuisine", tags.get("cuisine")),
            ("cafe", tags.get("cafe")),
        )
        if value
    ]
    for key, value in exact:
        if (key, value) in {
            ("amenity", "cafe"),
            ("shop", "coffee"),
            ("cuisine", "coffee_shop"),
            ("cafe", "yes"),
        }:
            return 1.0, f"{key}={value}", [f"OSM {key}={value}"]
    category_text = " ".join(str(value) for _, value in exact)
    if any(signal in category_text for signal in LIKELY_CATEGORY_SIGNALS):
        return (
            0.7,
            exact[0][1] if exact else "",
            [f"OSM {key}={value}" for key, value in exact],
        )
    if tags.get("amenity") == "restaurant" and any(
        signal in without_accents(name).casefold() for signal in NAME_SIGNALS
    ):
        return (
            0.4,
            "restaurant",
            ["OSM amenity=restaurant và tên có tín hiệu quán cà phê"],
        )
    return 0.0, exact[0][1] if exact else "", []


def parse_element(element: dict[str, Any]) -> dict[str, Any] | None:
    tags = {str(key): str(value) for key, value in element.get("tags", {}).items()}
    name = (
        tags.get("name:vi")
        or tags.get("name")
        or tags.get("brand")
        or tags.get("operator")
        or ""
    )
    display_name, normalized_name, _ = normalize_name(name)
    strength, category, reasons = _category(tags, display_name)
    latitude, longitude = _coordinates(element)
    if not strength or latitude is None or longitude is None:
        return None
    address = ", ".join(
        item
        for item in (
            " ".join(
                item
                for item in (tags.get("addr:housenumber"), tags.get("addr:street"))
                if item
            ),
            tags.get("addr:ward"),
            tags.get("addr:district"),
            tags.get("addr:city"),
        )
        if item
    )
    urls = [
        tags.get("website", ""),
        tags.get("contact:website", ""),
        tags.get("facebook", ""),
        tags.get("contact:facebook", ""),
        tags.get("instagram", ""),
        tags.get("contact:instagram", ""),
    ]
    website, facebook, instagram = split_social_urls([item for item in urls if item])
    osm_type = str(element["type"])
    osm_id = str(element["id"])
    return candidate(
        canonical_name=display_name,
        normalized_name=normalized_name,
        classification_reasons=reasons,
        address=address,
        ward=tags.get("addr:ward", ""),
        district=tags.get("addr:district", ""),
        city=tags.get("addr:city", "") or "Hồ Chí Minh",
        latitude=float(latitude),
        longitude=float(longitude),
        primary_category=category,
        category_evidence=[
            f"{key}={tags[key]}"
            for key in ("amenity", "shop", "cuisine", "cafe")
            if tags.get(key)
        ],
        brand=tags.get("brand", ""),
        phone=normalize_phone(tags.get("phone") or tags.get("contact:phone")),
        website=website,
        facebook_url=facebook,
        instagram_url=instagram,
        opening_hours=tags.get("opening_hours", ""),
        sources=["osm"],
        source_ids=[f"{osm_type}/{osm_id}"],
        source_record_urls=[f"https://www.openstreetmap.org/{osm_type}/{osm_id}"],
        coordinate_source="osm",
        source_attribution=SOURCE_ATTRIBUTIONS["osm"],
        _category_strength=strength,
        _source_confidence=1.0 if strength == 1.0 else strength,
        _name_signal=float(
            any(
                signal in without_accents(display_name).casefold()
                for signal in NAME_SIGNALS
            )
        ),
        _source_names=[display_name],
        _raw_evidence=[json.dumps(tags, ensure_ascii=False, sort_keys=True)],
    )


def process(payload: dict[str, Any]) -> int:
    seen: set[tuple[str, str]] = set()
    rows: list[dict[str, Any]] = []
    for element in payload.get("elements", []):
        key = (str(element.get("type")), str(element.get("id")))
        if key in seen:
            continue
        seen.add(key)
        parsed = parse_element(element)
        if parsed:
            rows.append(parsed)
    write_parquet(rows, OSM_PROCESSED_FILE)
    return len(rows)


def crawl(refresh: bool = False) -> dict[str, Any]:
    cache_fresh = (
        OSM_RAW_FILE.exists()
        and (time.time() - OSM_RAW_FILE.stat().st_mtime)
        <= RAW_CACHE_MAX_AGE_HOURS * 3600
    )
    if cache_fresh and not refresh:
        payload = json.loads(OSM_RAW_FILE.read_text(encoding="utf-8"))
    else:
        payload = _request(build_query(use_admin_area=True))
        if not payload.get("elements"):
            payload = _request(build_query(use_admin_area=False))
        OSM_RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        OSM_RAW_FILE.write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
    return {
        "raw_count": len(payload.get("elements", [])),
        "filtered_count": process(payload),
    }
