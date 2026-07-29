from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
EXPORT_DIR = DATA_DIR / "exports"
REPORT_DIR = DATA_DIR / "reports"
BOUNDARY_DIR = DATA_DIR / "boundaries"

HCM_BBOX = (106.35, 10.35, 107.05, 11.20)
BOUNDARY_FILE = BOUNDARY_DIR / "ho_chi_minh_city.geojson"

OVERTURE_RAW_FILE = RAW_DIR / "overture" / "hcm_places.parquet"
OVERTURE_PROCESSED_FILE = PROCESSED_DIR / "overture_cafe_candidates.parquet"
OVERTURE_DISCOVERY_FILE = REPORT_DIR / "overture_category_discovery.csv"
OSM_RAW_FILE = RAW_DIR / "osm" / "hcm_cafes.json"
OSM_PROCESSED_FILE = PROCESSED_DIR / "osm_cafe_candidates.parquet"
NORMALIZED_FILE = PROCESSED_DIR / "hcm_cafe_candidates_normalized.parquet"
DEDUPED_FILE = PROCESSED_DIR / "hcm_cafe_candidates_deduplicated.parquet"
PIPELINE_STATE_FILE = REPORT_DIR / "hcm_cafe_pipeline_state.json"

MAIN_EXPORT_FILE = EXPORT_DIR / "hcm_cafe_candidates.csv"

OVERTURE_STAC_URL = "https://stac.overturemaps.org/catalog.json"
OVERTURE_S3_TEMPLATE = (
    "s3://overturemaps-us-west-2/release/{release}/theme=places/type=place/*.parquet"
)
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = (
    "GuCafeOpenPOIResearch/0.1 "
    "(https://github.com/dustin-dinh/gucafe-search; open-data batch job)"
)

RAW_CACHE_MAX_AGE_HOURS = 24 * 30
HTTP_TIMEOUT_SECONDS = 300
MAX_REQUEST_ATTEMPTS = 3
RETRY_BASE_SECONDS = 5

DISCOVERY_SIGNALS = (
    "cafe",
    "coffee",
    "espresso",
    "roastery",
    "tea",
    "bakery",
    "dessert",
    "beverage",
    "drink",
)
STRONG_CATEGORY_SIGNALS = (
    "cafe",
    "coffee_shop",
    "coffeehouse",
    "coffee_roaster",
    "espresso_bar",
)
LIKELY_CATEGORY_SIGNALS = (
    "tea",
    "bakery",
    "dessert",
    "beverage",
    "brunch",
    "coworking",
)
NAME_SIGNALS = (
    "cafe",
    "coffee",
    "cà phê",
    "ca phe",
    "espresso",
    "brew",
    "roast",
    "roastery",
    "trà bánh",
    "tra banh",
    "tiệm nước",
    "tiem nuoc",
)

CLASSIFICATION_WEIGHTS = {
    "category": 0.45,
    "source_confidence": 0.20,
    "name": 0.15,
    "multiple_sources": 0.10,
    "metadata": 0.10,
}
HIGH_CONFIDENCE_MIN = 0.85
MANUAL_REVIEW_MIN = 0.60

VERY_CLOSE_METERS = 25.0
POSSIBLE_SAME_PLACE_METERS = 60.0
MAX_DEFAULT_MATCH_METERS = 100.0
AUTO_MERGE_MIN = 0.90
PROBABLE_DUPLICATE_MIN = 0.72
MATCH_WEIGHTS = {
    "spatial": 0.35,
    "name": 0.30,
    "address": 0.15,
    "phone": 0.10,
    "website_or_social": 0.10,
}

SOURCE_ATTRIBUTIONS = {
    "overture": "Overture Maps Foundation (source data may include OpenStreetMap)",
    "osm": "© OpenStreetMap contributors, ODbL",
}
