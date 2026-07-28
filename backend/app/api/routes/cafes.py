from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_cafe_service
from app.schemas.cafe import Cafe, CafeFilters, CafeListResponse
from app.services.cafe_service import CafeService

router = APIRouter(prefix="/cafes", tags=["cafes"])


@router.get("", response_model=CafeListResponse)
def list_cafes(
    service: Annotated[CafeService, Depends(get_cafe_service)],
    q: str | None = None,
    vibes: str | None = None,
    min_rating: Annotated[float | None, Query(ge=0, le=5)] = None,
    max_price: Annotated[int | None, Query(ge=0)] = None,
    district: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> CafeListResponse:
    filters = CafeFilters(
        q=q,
        vibes=[vibe.strip() for vibe in vibes.split(",") if vibe.strip()]
        if vibes
        else [],
        min_rating=min_rating,
        max_price=max_price,
        district=district,
        limit=limit,
        offset=offset,
    )
    return service.list_cafes(filters)


@router.get("/{slug}", response_model=Cafe)
def get_cafe(
    slug: str,
    service: Annotated[CafeService, Depends(get_cafe_service)],
) -> Cafe:
    return service.get_cafe(slug)
