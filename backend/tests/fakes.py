from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.repositories.admin_repository import AdminConflictError, AdminNotFoundError
from app.schemas.admin import (
    AdminUser,
    AmenityAssignment,
    AmenityItem,
    AmenityWrite,
    CafeAdmin,
    CafeAdminPatch,
    CafeAdminWrite,
    ImageItem,
    ImageWrite,
    OpeningHourWrite,
    SocialLinkItem,
    SocialLinkWrite,
    StoredUser,
    VibeScore,
    VibeTag,
)


class FakeAdminRepository:
    def __init__(self, user: StoredUser) -> None:
        self.user = user
        self.login_recorded = False
        self.cafes: dict[UUID, CafeAdmin] = {}
        self.images: dict[UUID, list[ImageItem]] = {}
        self.social_links: dict[UUID, list[SocialLinkItem]] = {}
        self.amenities = [
            AmenityItem(id=uuid4(), name="Wi-Fi", icon="wifi", description=None)
        ]
        self.vibes = [
            VibeTag(id=uuid4(), code="study", name="Học bài", description=None)
        ]

    def get_user_by_email(self, email: str) -> StoredUser | None:
        return self.user if email.casefold() == self.user.email.casefold() else None

    def get_user_by_id(self, user_id: UUID) -> StoredUser | None:
        return self.user if user_id == self.user.id else None

    def record_login(self, _: UUID) -> None:
        self.login_recorded = True

    def list_cafes(
        self, query: str | None, status: str | None, limit: int, offset: int
    ) -> tuple[list[CafeAdmin], int]:
        items = list(self.cafes.values())
        if query:
            items = [item for item in items if query.casefold() in item.name.casefold()]
        if status:
            items = [item for item in items if item.status == status]
        return items[offset : offset + limit], len(items)

    def get_cafe(self, cafe_id: UUID) -> CafeAdmin:
        if cafe_id not in self.cafes:
            raise AdminNotFoundError("Cafe not found")
        return self.cafes[cafe_id]

    def create_cafe(self, data: CafeAdminWrite, _: AdminUser) -> CafeAdmin:
        if any(item.slug == data.slug for item in self.cafes.values()):
            raise AdminConflictError("Slug already exists")
        now = datetime.now(UTC)
        cafe = CafeAdmin(
            id=uuid4(),
            created_at=now,
            updated_at=now,
            **data.model_dump(mode="json"),
        )
        self.cafes[cafe.id] = cafe
        return cafe

    def update_cafe(
        self, cafe_id: UUID, patch: CafeAdminPatch, _: AdminUser
    ) -> CafeAdmin:
        current = self.get_cafe(cafe_id)
        values = current.model_dump()
        values.update(patch.model_dump(exclude_unset=True))
        updated = CafeAdmin.model_validate(values)
        self.cafes[cafe_id] = updated
        return updated

    def hide_cafe(self, cafe_id: UUID, _: AdminUser) -> CafeAdmin:
        return self.update_cafe(cafe_id, CafeAdminPatch(status="hidden"), self.user)

    def list_images(self, cafe_id: UUID) -> list[ImageItem]:
        self.get_cafe(cafe_id)
        return self.images.get(cafe_id, [])

    def create_image(self, cafe_id: UUID, data: ImageWrite, _: AdminUser) -> ImageItem:
        self.get_cafe(cafe_id)
        item = ImageItem(id=uuid4(), **data.model_dump())
        self.images.setdefault(cafe_id, []).append(item)
        return item

    def update_image(
        self, cafe_id: UUID, image_id: UUID, data: ImageWrite, _: AdminUser
    ) -> ImageItem:
        items = self.list_images(cafe_id)
        for index, item in enumerate(items):
            if item.id == image_id:
                items[index] = ImageItem(id=image_id, **data.model_dump())
                return items[index]
        raise AdminNotFoundError("Image not found")

    def delete_image(self, cafe_id: UUID, image_id: UUID, _: AdminUser) -> None:
        items = self.list_images(cafe_id)
        before = len(items)
        self.images[cafe_id] = [item for item in items if item.id != image_id]
        if len(self.images[cafe_id]) == before:
            raise AdminNotFoundError("Image not found")

    def list_social_links(self, cafe_id: UUID) -> list[SocialLinkItem]:
        self.get_cafe(cafe_id)
        return self.social_links.get(cafe_id, [])

    def create_social_link(
        self, cafe_id: UUID, data: SocialLinkWrite, _: AdminUser
    ) -> SocialLinkItem:
        self.get_cafe(cafe_id)
        item = SocialLinkItem(id=uuid4(), **data.model_dump())
        self.social_links.setdefault(cafe_id, []).append(item)
        return item

    def update_social_link(
        self,
        cafe_id: UUID,
        social_id: UUID,
        data: SocialLinkWrite,
        _: AdminUser,
    ) -> SocialLinkItem:
        items = self.list_social_links(cafe_id)
        for index, item in enumerate(items):
            if item.id == social_id:
                items[index] = SocialLinkItem(id=social_id, **data.model_dump())
                return items[index]
        raise AdminNotFoundError("Social link not found")

    def delete_social_link(self, cafe_id: UUID, social_id: UUID, _: AdminUser) -> None:
        items = self.list_social_links(cafe_id)
        before = len(items)
        self.social_links[cafe_id] = [item for item in items if item.id != social_id]
        if len(self.social_links[cafe_id]) == before:
            raise AdminNotFoundError("Social link not found")

    def replace_opening_hours(
        self, cafe_id: UUID, items: list[OpeningHourWrite], _: AdminUser
    ) -> list[OpeningHourWrite]:
        self.get_cafe(cafe_id)
        if len({item.day_of_week for item in items}) != len(items):
            raise AdminConflictError("day_of_week must be unique")
        return items

    def list_amenities(self) -> list[AmenityItem]:
        return self.amenities

    def create_amenity(self, data: AmenityWrite) -> AmenityItem:
        item = AmenityItem(id=uuid4(), **data.model_dump())
        self.amenities.append(item)
        return item

    def update_amenity(self, amenity_id: UUID, data: AmenityWrite) -> AmenityItem:
        for index, item in enumerate(self.amenities):
            if item.id == amenity_id:
                self.amenities[index] = AmenityItem(id=amenity_id, **data.model_dump())
                return self.amenities[index]
        raise AdminNotFoundError("Amenity not found")

    def replace_amenities(
        self, cafe_id: UUID, items: list[AmenityAssignment], _: AdminUser
    ) -> list[AmenityAssignment]:
        self.get_cafe(cafe_id)
        return items

    def list_vibes(self) -> list[VibeTag]:
        return self.vibes

    def replace_vibes(
        self, cafe_id: UUID, items: list[VibeScore], _: AdminUser
    ) -> list[VibeScore]:
        self.get_cafe(cafe_id)
        return items

    def import_cafes(
        self, items: list[CafeAdminWrite], actor: AdminUser
    ) -> list[CafeAdmin]:
        if any(
            incoming.slug == existing.slug
            for incoming in items
            for existing in self.cafes.values()
        ):
            raise AdminConflictError("Import rolled back")
        return [self.create_cafe(item, actor) for item in items]
