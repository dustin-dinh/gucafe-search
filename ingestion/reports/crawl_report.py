from __future__ import annotations

import json
from collections import Counter
from typing import Any

from ingestion.config import REPORT_DIR


def _counts(rows: list[dict[str, Any]]) -> dict[str, Any]:
    tiers = Counter(row.get("classification_tier") or "unknown" for row in rows)
    districts = Counter(row.get("district") or "(missing)" for row in rows)
    categories = Counter(row.get("primary_category") or "(missing)" for row in rows)
    sources = Counter(source for row in rows for source in (row.get("sources") or []))
    return {
        "final_candidate_count": len(rows),
        "high_confidence_count": tiers["high_confidence"],
        "manual_review_count": tiers["manual_review"],
        "low_confidence_count": tiers["low_confidence"],
        "duplicate_groups": len(
            {row["duplicate_group_id"] for row in rows if row.get("duplicate_group_id")}
        ),
        "auto_merges": sum(row.get("dedup_status") == "auto_merged" for row in rows),
        "probable_duplicates": sum(
            row.get("dedup_status") == "probable_duplicate" for row in rows
        ),
        "by_district": dict(districts.most_common()),
        "by_source": dict(sources.most_common()),
        "by_category": dict(categories.most_common()),
        "missing_address": sum(not row.get("address") for row in rows),
        "missing_district": sum(not row.get("district") for row in rows),
        "missing_phone": sum(not row.get("phone") for row in rows),
        "missing_website": sum(not row.get("website") for row in rows),
        "outside_boundary": sum(
            not row.get("inside_hcm_boundary", False) for row in rows
        ),
    }


def write_report(rows: list[dict[str, Any]], state: dict[str, Any]) -> dict[str, Any]:
    summary = {**state, **_counts(rows)}
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = REPORT_DIR / "hcm_cafe_crawl_summary.json"
    json_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    source_errors = state.get("source_errors", {})
    lines = [
        "# Báo cáo crawl candidate quán cà phê TP.HCM",
        "",
        f"- Trạng thái: **{state.get('status', 'UNKNOWN')}**",
        f"- Bắt đầu: {state.get('started_at', '')}",
        f"- Hoàn tất: {state.get('completed_at', '')}",
        f"- Overture release: {state.get('overture_release', '') or 'không có'}",
        f"- Boundary method: {state.get('boundary_method', '')}",
        f"- Cảnh báo boundary: {state.get('boundary_warning', '') or 'không'}",
        "",
        "## Số lượng",
        "",
        f"- Raw Overture: {state.get('overture_raw_count', 0)}",
        f"- Filtered Overture: {state.get('overture_filtered_count', 0)}",
        f"- Raw OSM: {state.get('osm_raw_count', 0)}",
        f"- Filtered OSM: {state.get('osm_filtered_count', 0)}",
        f"- Combined before dedup: {state.get('combined_before_dedup', 0)}",
        f"- Duplicate groups: {summary['duplicate_groups']}",
        f"- Auto merges: {summary['auto_merges']}",
        f"- Probable duplicates: {summary['probable_duplicates']}",
        f"- Final candidates: {summary['final_candidate_count']}",
        f"- High confidence: {summary['high_confidence_count']}",
        f"- Manual review: {summary['manual_review_count']}",
        f"- Low confidence: {summary['low_confidence_count']}",
        f"- Thiếu address: {summary['missing_address']}",
        f"- Thiếu district: {summary['missing_district']}",
        f"- Thiếu phone: {summary['missing_phone']}",
        f"- Thiếu website: {summary['missing_website']}",
        f"- Ngoài polygon/bbox: {summary['outside_boundary']}",
        "",
        "## Theo nguồn",
        "",
    ]
    lines.extend(f"- {key}: {value}" for key, value in summary["by_source"].items())
    lines.extend(("", "## Theo district", ""))
    lines.extend(f"- {key}: {value}" for key, value in summary["by_district"].items())
    lines.extend(("", "## Theo category", ""))
    lines.extend(f"- {key}: {value}" for key, value in summary["by_category"].items())
    lines.extend(("", "## Lỗi nguồn", ""))
    if source_errors:
        lines.extend(f"- {key}: {value}" for key, value in source_errors.items())
    else:
        lines.append("- Không")
    lines.extend(
        (
            "",
            (
                "> Đây là dữ liệu candidate chưa được xác minh. Báo cáo không tuyên "
                "bố độ phủ 90% và không có dữ liệu Google Maps được scrape."
            ),
            "",
        )
    )
    (REPORT_DIR / "hcm_cafe_crawl_summary.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return summary
