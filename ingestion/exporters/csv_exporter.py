from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Any

from ingestion.config import EXPORT_DIR, REPORT_DIR
from ingestion.models import FINAL_COLUMNS


def _value(value: Any) -> Any:
    if isinstance(value, list):
        value = "|".join(str(item) for item in value if item not in (None, ""))
    if isinstance(value, str):
        return " ".join(value.split())
    return value


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FINAL_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {column: _value(row.get(column, "")) for column in FINAL_COLUMNS}
            )


def _sample(
    rows: list[dict[str, Any]], tier: str | None, status: str | None, count: int
) -> list[dict[str, Any]]:
    pool = [
        row
        for row in rows
        if (tier is None or row.get("classification_tier") == tier)
        and (status is None or row.get("dedup_status") == status)
    ]
    return random.Random(20260729 + count).sample(pool, min(count, len(pool)))


def _manual_findings(rows: list[dict[str, Any]], sample: list[dict[str, Any]]) -> None:
    unreasonable_coordinates = sum(
        not (10.35 <= float(row["latitude"]) <= 11.20)
        or not (106.35 <= float(row["longitude"]) <= 107.05)
        for row in sample
        if row.get("latitude") is not None and row.get("longitude") is not None
    )
    no_category_evidence = sum(not row.get("category_evidence") for row in sample)
    no_coffee_word = sum(
        not any(
            signal in row.get("normalized_name", "")
            for signal in ("cafe", "coffee", "ca phe")
        )
        for row in sample
    )
    path = REPORT_DIR / "manual_sample_findings.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(
            (
                "# Kiểm tra mẫu nội bộ",
                "",
                f"- Số dòng mẫu: {len(sample)}",
                f"- Tọa độ ngoài bounding box sơ bộ: {unreasonable_coordinates}",
                f"- Thiếu category evidence: {no_category_evidence}",
                f"- Tên không chứa cafe/coffee/cà phê nhưng vẫn có evidence: {no_coffee_word}",
                "- Đây chỉ là kiểm tra logic nội bộ, không phải xác minh quán đang hoạt động.",
                "",
            )
        ),
        encoding="utf-8",
    )


def _attribution(rows: list[dict[str, Any]]) -> None:
    release = next(
        (str(row["overture_release"]) for row in rows if row.get("overture_release")),
        "không có",
    )
    crawled_at = next(
        (str(row["crawled_at"]) for row in rows if row.get("crawled_at")), "không có"
    )
    (EXPORT_DIR / "ATTRIBUTION.md").write_text(
        "\n".join(
            (
                "# Attribution",
                "",
                f"- Overture Maps release: `{release}`.",
                "- Overture Maps Foundation; từng feature có thể mang attribution nguồn riêng.",
                "- OpenStreetMap contributors, dữ liệu theo ODbL.",
                f"- Thời điểm crawl: `{crawled_at}`.",
                "- Tất cả record là candidate chưa được xác minh thủ công.",
                "- Pipeline không scrape hoặc gọi Google Maps/Google Places.",
                "",
            )
        ),
        encoding="utf-8",
    )


def export_all(
    rows: list[dict[str, Any]], output: Path, min_confidence: float = 0.0
) -> dict[str, int]:
    filtered = [
        row for row in rows if float(row.get("cafe_probability", 0.0)) >= min_confidence
    ]
    filtered.sort(
        key=lambda row: (
            -float(row.get("cafe_probability", 0.0)),
            str(row.get("district", "")).casefold(),
            str(row.get("canonical_name", "")).casefold(),
        )
    )
    groups = {
        output: filtered,
        EXPORT_DIR / "hcm_cafe_candidates_high_confidence.csv": [
            row
            for row in filtered
            if row.get("classification_tier") == "high_confidence"
        ],
        EXPORT_DIR / "hcm_cafe_candidates_manual_review.csv": [
            row for row in filtered if row.get("classification_tier") == "manual_review"
        ],
        EXPORT_DIR / "hcm_cafe_probable_duplicates.csv": [
            row for row in filtered if row.get("dedup_status") == "probable_duplicate"
        ],
        EXPORT_DIR / "hcm_cafe_missing_address.csv": [
            row for row in filtered if not row.get("address")
        ],
        EXPORT_DIR / "hcm_cafe_missing_district.csv": [
            row for row in filtered if not row.get("district")
        ],
    }
    for path, group in groups.items():
        write_csv(group, path)
    review_sample = (
        _sample(filtered, "high_confidence", None, 30)
        + _sample(filtered, "manual_review", None, 30)
        + _sample(filtered, None, "probable_duplicate", 20)
    )
    write_csv(review_sample, EXPORT_DIR / "hcm_cafe_review_sample.csv")
    _manual_findings(filtered, review_sample)
    _attribution(filtered)
    return {
        "final_count": len(filtered),
        "review_sample_count": len(review_sample),
    }
