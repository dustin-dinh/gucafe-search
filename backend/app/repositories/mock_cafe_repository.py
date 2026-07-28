import json
from pathlib import Path

from app.repositories.cafe_repository import CafeRepository
from app.schemas.cafe import Cafe, CafeFilters


class MockCafeRepository(CafeRepository):
    def __init__(self, data_path: Path | None = None) -> None:
        path = (
            data_path
            or Path(__file__).resolve().parents[1] / "data" / "cafes.sample.json"
        )
        with path.open(encoding="utf-8") as source:
            items = json.load(source)
            self._cafes = [
                Cafe.model_validate(
                    {
                        **item,
                        "images": item.get("images") or [item["cover_image_url"]],
                    }
                )
                for item in items
            ]

    def list(self, filters: CafeFilters) -> tuple[list[Cafe], int]:
        cafes = self._cafes
        if filters.q:
            query = filters.q.casefold().strip()
            cafes = [
                cafe
                for cafe in cafes
                if query in cafe.name.casefold() or query in cafe.address.casefold()
            ]
        if filters.vibes:
            requested = set(filters.vibes)
            cafes = [cafe for cafe in cafes if requested.intersection(cafe.vibes)]
        if filters.min_rating is not None:
            cafes = [cafe for cafe in cafes if cafe.avg_rating >= filters.min_rating]
        if filters.max_price is not None:
            cafes = [cafe for cafe in cafes if cafe.price_min <= filters.max_price]
        if filters.district:
            district = filters.district.casefold()
            cafes = [cafe for cafe in cafes if cafe.district.casefold() == district]

        total = len(cafes)
        return cafes[filters.offset : filters.offset + filters.limit], total

    def get_by_slug(self, slug: str) -> Cafe | None:
        return next((cafe for cafe in self._cafes if cafe.slug == slug), None)
