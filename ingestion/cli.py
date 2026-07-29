from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from ingestion.boundaries import Boundary
from ingestion.config import (
    DEDUPED_FILE,
    MAIN_EXPORT_FILE,
    NORMALIZED_FILE,
    OSM_PROCESSED_FILE,
    OVERTURE_PROCESSED_FILE,
    PIPELINE_STATE_FILE,
)
from ingestion.connectors import osm_overpass, overture
from ingestion.exporters import export_all
from ingestion.matching import deduplicate
from ingestion.models import read_parquet, utc_now, write_parquet
from ingestion.normalization.pipeline import normalize_all
from ingestion.reports import write_report

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")


def _read_state() -> dict[str, Any]:
    if not PIPELINE_STATE_FILE.exists():
        return {}
    return json.loads(PIPELINE_STATE_FILE.read_text(encoding="utf-8"))


def _save_state(state: dict[str, Any]) -> None:
    PIPELINE_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    PIPELINE_STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def run_normalize(
    boundary: Boundary,
    include_overture: bool = True,
    include_osm: bool = True,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if include_overture:
        rows.extend(read_parquet(OVERTURE_PROCESSED_FILE))
    if include_osm:
        rows.extend(read_parquet(OSM_PROCESSED_FILE))
    normalized = normalize_all(rows, boundary)
    write_parquet(normalized, NORMALIZED_FILE)
    return normalized


def run_deduplicate() -> list[dict[str, Any]]:
    rows = deduplicate(read_parquet(NORMALIZED_FILE))
    write_parquet(rows, DEDUPED_FILE)
    return rows


def crawl_hcm(args: argparse.Namespace) -> int:
    if args.dry_run:
        print(
            "DRY RUN: Boundary → Overture → OSM → Normalize → Classify "
            "→ Deduplicate → Export CSV → Report"
        )
        return 0
    state: dict[str, Any] = {
        "started_at": utc_now(),
        "source_errors": {},
        "overture_raw_count": 0,
        "overture_filtered_count": 0,
        "osm_raw_count": 0,
        "osm_filtered_count": 0,
    }
    boundary = Boundary.load(refresh=args.refresh)
    state["boundary_method"] = boundary.method
    state["boundary_warning"] = boundary.warning
    overture_ok = osm_ok = False
    if not args.skip_overture:
        try:
            result = overture.crawl(refresh=args.refresh)
            state["overture_release"] = result["release"]
            state["overture_raw_count"] = result["raw_count"]
            state["overture_filtered_count"] = result["filtered_count"]
            overture_ok = True
        except Exception as error:  # noqa: BLE001 - isolate independent source failure
            state["source_errors"]["overture"] = f"{type(error).__name__}: {error}"
    if not args.skip_osm:
        try:
            result = osm_overpass.crawl(refresh=args.refresh)
            state["osm_raw_count"] = result["raw_count"]
            state["osm_filtered_count"] = result["filtered_count"]
            osm_ok = True
        except Exception as error:  # noqa: BLE001 - isolate independent source failure
            state["source_errors"]["osm"] = f"{type(error).__name__}: {error}"
    normalized = run_normalize(
        boundary,
        include_overture=overture_ok,
        include_osm=osm_ok,
    )
    state["combined_before_dedup"] = len(normalized)
    rows = run_deduplicate()
    output = Path(args.output)
    export_all(rows, output, args.min_confidence)
    source_successes = int(overture_ok) + int(osm_ok)
    if source_successes == 2:
        state["status"] = "COMPLETED"
    elif source_successes == 1:
        state["status"] = "PARTIAL"
    else:
        state["status"] = "READY_TO_CRAWL"
    state["completed_at"] = utc_now()
    _save_state(state)
    write_report(rows, state)
    print(
        f"{state['status']}: {len(rows)} candidates → {output} "
        f"(boundary={boundary.method})"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m ingestion.cli",
        description="Thu thập open-POI cafe candidate TP.HCM để review thủ công.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    for name in ("crawl-overture", "crawl-osm"):
        command = commands.add_parser(name)
        command.add_argument("--refresh", action="store_true")

    commands.add_parser("normalize")
    commands.add_parser("deduplicate")

    export = commands.add_parser("export-csv")
    export.add_argument("--output", default=str(MAIN_EXPORT_FILE))
    export.add_argument("--min-confidence", type=float, default=0.0)

    commands.add_parser("report")

    crawl = commands.add_parser("crawl-hcm")
    crawl.add_argument("--refresh", action="store_true")
    crawl.add_argument("--skip-overture", action="store_true")
    crawl.add_argument("--skip-osm", action="store_true")
    crawl.add_argument("--min-confidence", type=float, default=0.0)
    crawl.add_argument("--output", default=str(MAIN_EXPORT_FILE))
    crawl.add_argument("--dry-run", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if getattr(args, "min_confidence", 0.0) not in [0.0] and not (
        0.0 <= args.min_confidence <= 1.0
    ):
        raise SystemExit("--min-confidence must be between 0 and 1")
    if args.command == "crawl-hcm":
        return crawl_hcm(args)
    if args.command == "crawl-overture":
        print(json.dumps(overture.crawl(args.refresh), ensure_ascii=False, indent=2))
    elif args.command == "crawl-osm":
        print(
            json.dumps(osm_overpass.crawl(args.refresh), ensure_ascii=False, indent=2)
        )
    elif args.command == "normalize":
        boundary = Boundary.load()
        print(f"Normalized: {len(run_normalize(boundary))}")
    elif args.command == "deduplicate":
        print(f"Deduplicated: {len(run_deduplicate())}")
    elif args.command == "export-csv":
        result = export_all(
            read_parquet(DEDUPED_FILE), Path(args.output), args.min_confidence
        )
        print(json.dumps(result, ensure_ascii=False))
    elif args.command == "report":
        print(
            json.dumps(
                write_report(read_parquet(DEDUPED_FILE), _read_state()),
                ensure_ascii=False,
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
