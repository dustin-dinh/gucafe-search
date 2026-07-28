from app.repositories.cafe_repository import CafeRepository
from app.schemas.cafe import Cafe, CafeFilters, CafeListResponse


class CafeNotFoundError(LookupError):
    pass


class CafeService:
    def __init__(self, repository: CafeRepository) -> None:
        self._repository = repository

    def list_cafes(self, filters: CafeFilters) -> CafeListResponse:
        items, total = self._repository.list(filters)
        return CafeListResponse(
            items=items,
            total=total,
            limit=filters.limit,
            offset=filters.offset,
        )

    def get_cafe(self, slug: str) -> Cafe:
        cafe = self._repository.get_by_slug(slug)
        if cafe is None:
            raise CafeNotFoundError(slug)
        return cafe
