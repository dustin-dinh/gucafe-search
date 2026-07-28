from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Cafe(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    description: str
    address: str
    ward: str | None = None
    district: str
    city: str
    latitude: float
    longitude: float
    price_min: int
    price_max: int
    avg_rating: float = Field(ge=0, le=5)
    cover_image_url: str
    images: list[str] = Field(default_factory=list)
    google_maps_url: str
    status: str
    vibes: list[str]
    amenities: list[str]
    opening_hours: dict[str, str]
    social_links: dict[str, str]
    last_verified_at: datetime


class CafeListResponse(BaseModel):
    items: list[Cafe]
    total: int
    limit: int
    offset: int


class CafeFilters(BaseModel):
    q: str | None = None
    vibes: list[str] = Field(default_factory=list)
    min_rating: float | None = Field(default=None, ge=0, le=5)
    max_price: int | None = Field(default=None, ge=0)
    district: str | None = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
