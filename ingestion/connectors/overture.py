from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter
from typing import Any

import duckdb
import httpx
import pyarrow.parquet as pq

from ingestion.config import (
    DISCOVERY_SIGNALS,
    HCM_BBOX,
    LIKELY_CATEGORY_SIGNALS,
    NAME_SIGNALS,
    OVERTURE_DISCOVERY_FILE,
    OVERTURE_PROCESSED_FILE,
    OVERTURE_RAW_FILE,
    OVERTURE_S3_TEMPLATE,
    OVERTURE_STAC_URL,
    SOURCE_ATTRIBUTIONS,
    STRONG_CATEGORY_SIGNALS,
    USER_AGENT,
)
from ingestion.models import candidate, write_parquet
from ingestion.normalization.names import normalize_name, without_accents
from ingestion.normalization.phones import normalize_phone
from ingestion.normalization.urls import split_social_urls

RELEASE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}\.\d+$")


def resolve_schema_fields(column_names: set[str]) -> dict[str, list[str]]:
    return {
        "category": [
            field
            for field in ("basic_category", "taxonomy", "categories")
            if field in column_names
        ],
        "optional": [
            field
            for field in (
                "names",
                "confidence",
                "addresses",
                "phones",
                "websites",
                "socials",
                "brand",
                "sources",
                "geometry",
                "bbox",
            )
            if field in column_names
        ],
    }


def current_release() -> str:
    configured = os.getenv("OVERTURE_RELEASE", "").strip()
    if configured:
        if not RELEASE_PATTERN.fullmatch(configured):
            raise ValueError("OVERTURE_RELEASE must look like YYYY-MM-DD.N")
        return configured
    response = httpx.get(
        OVERTURE_STAC_URL,
        headers={"User-Agent": USER_AGENT},
        timeout=30,
        follow_redirects=True,
    )
    response.raise_for_status()
    release = str(response.json().get("latest", ""))
    if not RELEASE_PATTERN.fullmatch(release):
        raise RuntimeError("Overture STAC did not return a valid latest release")
    return release


def _load_extension(connection: duckdb.DuckDBPyConnection, name: str) -> None:
    try:
        connection.execute(f"LOAD {name}")
    except duckdb.Error:
        connection.execute(f"INSTALL {name}")
        connection.execute(f"LOAD {name}")


def _sql_json(column: str, columns: set[str]) -> str:
    return f"to_json({column})" if column in columns else "NULL"


def download_bbox(release: str, refresh: bool = False) -> int:
    if OVERTURE_RAW_FILE.exists() and not refresh:
        return pq.read_metadata(OVERTURE_RAW_FILE).num_rows
    OVERTURE_RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
    uri = OVERTURE_S3_TEMPLATE.format(release=release)
    connection = duckdb.connect()
    try:
        _load_extension(connection, "httpfs")
        _load_extension(connection, "spatial")
        connection.execute("SET s3_region='us-west-2'")
        description = connection.execute(
            f"DESCRIBE SELECT * FROM read_parquet('{uri}')"
        ).fetchall()
        columns = {row[0] for row in description}
        schema = resolve_schema_fields(columns)
        if "id" not in columns or "bbox" not in columns or not schema["category"]:
            raise RuntimeError(
                "Unsupported Overture Places schema: id, bbox or category fields missing"
            )
        category_select = ",\n".join(
            f"{_sql_json(field, columns)} AS {field}_json"
            for field in ("basic_category", "taxonomy", "categories")
        )
        output = OVERTURE_RAW_FILE.as_posix().replace("'", "''")
        xmin, ymin, xmax, ymax = HCM_BBOX
        query = f"""
            COPY (
                SELECT
                    id AS source_id,
                    {_sql_json("names", columns)} AS names_json,
                    {category_select},
                    {"confidence" if "confidence" in columns else "NULL"} AS confidence,
                    {_sql_json("addresses", columns)} AS addresses_json,
                    {_sql_json("phones", columns)} AS phones_json,
                    {_sql_json("websites", columns)} AS websites_json,
                    {_sql_json("socials", columns)} AS socials_json,
                    {_sql_json("brand", columns)} AS brand_json,
                    {_sql_json("sources", columns)} AS sources_json,
                    bbox.xmin AS longitude,
                    bbox.ymin AS latitude,
                    {
            "ST_AsWKB(geometry)" if "geometry" in columns else "NULL"
        } AS geometry,
                    '{release}' AS release
                FROM read_parquet('{uri}')
                WHERE bbox.xmin BETWEEN {xmin} AND {xmax}
                  AND bbox.ymin BETWEEN {ymin} AND {ymax}
            ) TO '{output}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
        connection.execute(query)
    finally:
        connection.close()
    return pq.read_metadata(OVERTURE_RAW_FILE).num_rows


def _json(value: Any, fallback: Any) -> Any:
    if value is None:
        return fallback
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return fallback


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for child in value for item in _strings(child)]
    if isinstance(value, dict):
        return [item for child in value.values() for item in _strings(child)]
    return []


def _names(value: Any) -> tuple[str, list[str]]:
    data = _json(value, {})
    if not isinstance(data, dict):
        return "", []
    primary = str(data.get("primary") or "")
    alternates = [
        item
        for item in _strings(
            {key: val for key, val in data.items() if key != "primary"}
        )
        if item and item != primary and len(item) < 200
    ]
    return primary, list(dict.fromkeys(alternates))


def _address(value: Any) -> tuple[str, str, str, str]:
    data = _json(value, [])
    first = data[0] if isinstance(data, list) and data else data
    if not isinstance(first, dict):
        return "", "", "", "Hồ Chí Minh"
    address = str(first.get("freeform") or "")
    locality = str(first.get("locality") or "")
    region = str(first.get("region") or "")
    country = str(first.get("country") or "")
    if not address:
        address = ", ".join(item for item in (locality, region, country) if item)
    district = (
        locality
        if "quận" in locality.casefold() or "district" in locality.casefold()
        else ""
    )
    return address, "", district, "Hồ Chí Minh"


def _category_values(row: dict[str, Any]) -> list[str]:
    values = _strings(_json(row.get("basic_category_json"), []))
    values.extend(_strings(_json(row.get("taxonomy_json"), [])))
    if not values:
        values.extend(_strings(_json(row.get("categories_json"), [])))
    return list(dict.fromkeys(item for item in values if item))


def _category_strength(values: list[str], name: str) -> tuple[float, str, list[str]]:
    flattened = " | ".join(values)
    normalized = without_accents(flattened).casefold().replace(" ", "_")
    strong = next(
        (signal for signal in STRONG_CATEGORY_SIGNALS if signal in normalized), ""
    )
    if strong:
        return 1.0, strong, [f"Overture category={strong}"]
    likely = next(
        (signal for signal in LIKELY_CATEGORY_SIGNALS if signal in normalized), ""
    )
    has_name_signal = any(
        signal in without_accents(name).casefold() for signal in NAME_SIGNALS
    )
    if likely and has_name_signal:
        return (
            0.7,
            likely,
            [
                f"Overture category={likely}",
                "Tên có tín hiệu quán cà phê",
            ],
        )
    if has_name_signal and values:
        return 0.4, values[0], ["Category rộng và tên có tín hiệu quán cà phê"]
    return 0.0, values[0] if values else "", []


def process(release: str) -> int:
    table = pq.read_table(OVERTURE_RAW_FILE)
    rows = table.to_pylist()
    discovery: Counter[str] = Counter()
    output: list[dict[str, Any]] = []
    for row in rows:
        category_values = _category_values(row)
        for value in category_values:
            if any(signal in value.casefold() for signal in DISCOVERY_SIGNALS):
                discovery[value] += 1
        primary_name, alternate_names = _names(row.get("names_json"))
        display_name, normalized_name, _ = normalize_name(primary_name)
        strength, primary_category, reasons = _category_strength(
            category_values, display_name
        )
        if not strength:
            continue
        address, ward, district, city = _address(row.get("addresses_json"))
        phones = _strings(_json(row.get("phones_json"), []))
        websites = _strings(_json(row.get("websites_json"), []))
        socials = _strings(_json(row.get("socials_json"), []))
        website, facebook, instagram = split_social_urls(websites + socials)
        brand_values = _strings(_json(row.get("brand_json"), []))
        confidence = float(row.get("confidence") or 0.0)
        source_id = str(row["source_id"])
        output.append(
            candidate(
                canonical_name=display_name,
                normalized_name=normalized_name,
                alternate_names=alternate_names,
                classification_reasons=reasons,
                address=address,
                ward=ward,
                district=district,
                city=city,
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                primary_category=primary_category,
                category_evidence=category_values,
                brand=brand_values[0] if brand_values else "",
                phone=normalize_phone(phones[0] if phones else ""),
                website=website,
                facebook_url=facebook,
                instagram_url=instagram,
                sources=["overture"],
                source_ids=[source_id],
                source_record_urls=[
                    f"https://explore.overturemaps.org/?id={source_id}"
                ],
                overture_confidence=confidence,
                overture_release=release,
                coordinate_source="overture",
                source_attribution=SOURCE_ATTRIBUTIONS["overture"],
                _category_strength=strength,
                _source_confidence=confidence,
                _name_signal=float(
                    any(
                        signal in without_accents(display_name).casefold()
                        for signal in NAME_SIGNALS
                    )
                ),
                _source_names=[display_name],
                _raw_evidence=[json.dumps(row.get("sources_json"), ensure_ascii=False)],
            )
        )
    write_parquet(output, OVERTURE_PROCESSED_FILE)
    OVERTURE_DISCOVERY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OVERTURE_DISCOVERY_FILE.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["category_or_taxonomy", "record_count"])
        writer.writerows(discovery.most_common())
    return len(output)


def crawl(refresh: bool = False) -> dict[str, Any]:
    release = current_release()
    cache_release = ""
    if OVERTURE_RAW_FILE.exists() and not refresh:
        try:
            cached = pq.read_table(OVERTURE_RAW_FILE, columns=["release"])
            if cached.num_rows:
                cache_release = str(cached.column("release")[0].as_py())
        except Exception:  # noqa: BLE001 - a corrupt cache is replaced from source
            cache_release = ""
    raw_count = download_bbox(release, refresh or cache_release != release)
    return {
        "release": release,
        "raw_count": raw_count,
        "filtered_count": process(release),
    }
