from datetime import datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

CafeStatus = Literal["draft", "active", "hidden", "closed"]


class AdminUser(BaseModel):
    id: UUID
    full_name: str
    email: str
    role: str
    is_active: bool = True


class StoredUser(AdminUser):
    password_hash: str


class AdminLoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=1024)


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: AdminUser


class CafeAdminWrite(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=220)
    description: str | None = None
    address: str = Field(min_length=1)
    ward: str | None = Field(default=None, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    city: str = Field(min_length=1, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    price_min: int | None = Field(default=None, ge=0)
    price_max: int | None = Field(default=None, ge=0)
    avg_rating: float = Field(default=0, ge=0, le=5)
    cover_image_url: HttpUrl | None = None
    google_maps_url: HttpUrl | None = None
    status: CafeStatus = "draft"
    last_verified_at: datetime | None = None

    @model_validator(mode="after")
    def validate_price_range(self) -> "CafeAdminWrite":
        if (
            self.price_min is not None
            and self.price_max is not None
            and self.price_max < self.price_min
        ):
            raise ValueError("price_max must be greater than or equal to price_min")
        return self


class CafeAdminPatch(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(
        default=None, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=220
    )
    description: str | None = None
    address: str | None = Field(default=None, min_length=1)
    ward: str | None = Field(default=None, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    price_min: int | None = Field(default=None, ge=0)
    price_max: int | None = Field(default=None, ge=0)
    avg_rating: float | None = Field(default=None, ge=0, le=5)
    cover_image_url: HttpUrl | None = None
    google_maps_url: HttpUrl | None = None
    status: CafeStatus | None = None
    last_verified_at: datetime | None = None


class CafeAdmin(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    address: str
    ward: str | None
    district: str | None
    city: str
    latitude: float
    longitude: float
    price_min: int | None
    price_max: int | None
    avg_rating: float
    cover_image_url: str | None
    google_maps_url: str | None
    status: CafeStatus
    last_verified_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CafeAdminList(BaseModel):
    items: list[CafeAdmin]
    total: int
    limit: int
    offset: int


class ImageWrite(BaseModel):
    image_url: HttpUrl
    source_type: Literal["external", "owner", "community"] = "external"
    caption: str | None = Field(default=None, max_length=255)
    is_cover: bool = False
    sort_order: int = Field(default=0, ge=0)


class ImageItem(ImageWrite):
    id: UUID


class SocialLinkWrite(BaseModel):
    platform: Literal["facebook", "instagram", "tiktok", "website"]
    url: HttpUrl
    is_official: bool = False


class SocialLinkItem(SocialLinkWrite):
    id: UUID


class OpeningHourWrite(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    open_time: time | None = None
    close_time: time | None = None
    is_closed: bool = False

    @model_validator(mode="after")
    def validate_time_pair(self) -> "OpeningHourWrite":
        if self.is_closed and (
            self.open_time is not None or self.close_time is not None
        ):
            raise ValueError("Closed days cannot have opening times")
        if not self.is_closed and (self.open_time is None or self.close_time is None):
            raise ValueError("Open days require open_time and close_time")
        return self


class AmenityWrite(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    icon: str | None = Field(default=None, max_length=100)
    description: str | None = None


class AmenityItem(AmenityWrite):
    id: UUID


class AmenityAssignment(BaseModel):
    amenity_id: UUID
    available: bool = True
    notes: str | None = None


class AmenityAssignments(BaseModel):
    items: list[AmenityAssignment]


class VibeTag(BaseModel):
    id: UUID
    code: str
    name: str
    description: str | None


class VibeScore(BaseModel):
    vibe_tag_id: UUID
    score: float = Field(ge=0, le=1)
    source: Literal["admin"] = "admin"


class VibeScores(BaseModel):
    items: list[VibeScore]


class ImportCafe(CafeAdminWrite):
    pass


class CafeImportRequest(BaseModel):
    items: list[dict[str, object]]
    dry_run: bool = True


class ImportErrorItem(BaseModel):
    index: int
    field: str
    message: str


class CafeImportResponse(BaseModel):
    valid: int
    invalid: int
    imported: int
    errors: list[ImportErrorItem]


class AuditEntry(BaseModel):
    action: str
    entity_type: str
    entity_id: UUID
    created_at: datetime
