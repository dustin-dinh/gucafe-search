from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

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


class AdminNotFoundError(LookupError):
    pass


class AdminConflictError(ValueError):
    pass


_CAFE_SELECT = """
SELECT
    cafe_id AS id, name, slug, description, address, ward, district, city,
    ST_Y(location::geometry) AS latitude,
    ST_X(location::geometry) AS longitude,
    price_min, price_max, avg_rating::float AS avg_rating,
    cover_image_url, google_maps_url, status, last_verified_at,
    created_at, updated_at
FROM cafes
"""


class PostgresAdminRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _user(row: object) -> StoredUser | None:
        if row is None:
            return None
        return StoredUser.model_validate(dict(row))  # type: ignore[arg-type]

    def get_user_by_email(self, email: str) -> StoredUser | None:
        row = (
            self.session.execute(
                text(
                    """
                    SELECT user_id AS id, full_name, email, role, is_active,
                           password_hash
                    FROM users WHERE lower(email) = lower(:email)
                    """
                ),
                {"email": email},
            )
            .mappings()
            .one_or_none()
        )
        return self._user(row)

    def get_user_by_id(self, user_id: UUID) -> StoredUser | None:
        row = (
            self.session.execute(
                text(
                    """
                    SELECT user_id AS id, full_name, email, role, is_active,
                           password_hash
                    FROM users WHERE user_id = :user_id
                    """
                ),
                {"user_id": user_id},
            )
            .mappings()
            .one_or_none()
        )
        return self._user(row)

    def record_login(self, user_id: UUID) -> None:
        self.session.execute(
            text("UPDATE users SET last_login_at = now() WHERE user_id = :user_id"),
            {"user_id": user_id},
        )
        self.session.commit()

    def list_cafes(
        self,
        query: str | None,
        status: str | None,
        limit: int,
        offset: int,
    ) -> tuple[list[CafeAdmin], int]:
        where = """
        WHERE (:query IS NULL OR name ILIKE :query OR address ILIKE :query)
          AND (:status IS NULL OR status = :status)
        """
        params = {
            "query": f"%{query.strip()}%" if query else None,
            "status": status,
            "limit": limit,
            "offset": offset,
        }
        total = self.session.scalar(text(f"SELECT count(*) FROM cafes {where}"), params)
        rows = (
            self.session.execute(
                text(
                    f"{_CAFE_SELECT} {where} "
                    "ORDER BY updated_at DESC, name LIMIT :limit OFFSET :offset"
                ),
                params,
            )
            .mappings()
            .all()
        )
        return [CafeAdmin.model_validate(dict(row)) for row in rows], int(total or 0)

    def get_cafe(self, cafe_id: UUID) -> CafeAdmin:
        row = (
            self.session.execute(
                text(f"{_CAFE_SELECT} WHERE cafe_id = :cafe_id"),
                {"cafe_id": cafe_id},
            )
            .mappings()
            .one_or_none()
        )
        if not row:
            raise AdminNotFoundError("Cafe not found")
        return CafeAdmin.model_validate(dict(row))

    @staticmethod
    def _cafe_params(data: CafeAdminWrite) -> dict[str, object]:
        return data.model_dump(mode="json")

    def create_cafe(self, data: CafeAdminWrite, actor: AdminUser) -> CafeAdmin:
        try:
            cafe_id = self._insert_cafe(data, actor)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError("Slug already exists") from error
        return self.get_cafe(cafe_id)

    def _insert_cafe(self, data: CafeAdminWrite, actor: AdminUser) -> UUID:
        params = {**self._cafe_params(data), "actor_id": actor.id}
        cafe_id = self.session.scalar(
            text(
                """
                INSERT INTO cafes (
                    created_by, updated_by, name, slug, description, address,
                    ward, district, city, location, price_min, price_max,
                    avg_rating, cover_image_url, google_maps_url, status,
                    last_verified_at
                ) VALUES (
                    :actor_id, :actor_id, :name, :slug, :description, :address,
                    :ward, :district, :city,
                    ST_SetSRID(ST_MakePoint(:longitude, :latitude), 4326)::geography,
                    :price_min, :price_max, :avg_rating, :cover_image_url,
                    :google_maps_url, :status, :last_verified_at
                )
                RETURNING cafe_id
                """
            ),
            params,
        )
        if cafe_id is None:
            raise RuntimeError("Cafe insert did not return an id")
        self._audit(actor.id, "create", "cafe", cafe_id)
        return cafe_id

    def update_cafe(
        self,
        cafe_id: UUID,
        patch: CafeAdminPatch,
        actor: AdminUser,
    ) -> CafeAdmin:
        current = self.get_cafe(cafe_id)
        values = current.model_dump(
            exclude={"id", "created_at", "updated_at"}, mode="json"
        )
        values.update(patch.model_dump(exclude_unset=True, mode="json"))
        data = CafeAdminWrite.model_validate(values)
        params = {
            **self._cafe_params(data),
            "cafe_id": cafe_id,
            "actor_id": actor.id,
        }
        try:
            self.session.execute(
                text(
                    """
                    UPDATE cafes SET
                        name=:name, slug=:slug, description=:description,
                        address=:address, ward=:ward, district=:district, city=:city,
                        location=ST_SetSRID(
                            ST_MakePoint(:longitude, :latitude), 4326
                        )::geography,
                        price_min=:price_min, price_max=:price_max,
                        avg_rating=:avg_rating, cover_image_url=:cover_image_url,
                        google_maps_url=:google_maps_url, status=:status,
                        last_verified_at=:last_verified_at, updated_by=:actor_id,
                        updated_at=now()
                    WHERE cafe_id=:cafe_id
                    """
                ),
                params,
            )
            self._audit(actor.id, "update", "cafe", cafe_id)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError("Slug already exists") from error
        return self.get_cafe(cafe_id)

    def hide_cafe(self, cafe_id: UUID, actor: AdminUser) -> CafeAdmin:
        self.get_cafe(cafe_id)
        self.session.execute(
            text(
                """
                UPDATE cafes
                SET status='hidden', updated_by=:actor_id, updated_at=now()
                WHERE cafe_id=:cafe_id
                """
            ),
            {"cafe_id": cafe_id, "actor_id": actor.id},
        )
        self._audit(actor.id, "hide", "cafe", cafe_id)
        self.session.commit()
        return self.get_cafe(cafe_id)

    def list_images(self, cafe_id: UUID) -> list[ImageItem]:
        self.get_cafe(cafe_id)
        rows = (
            self.session.execute(
                text(
                    """
                    SELECT image_id AS id, image_url, source_type, caption,
                           is_cover, sort_order
                    FROM cafe_images WHERE cafe_id=:cafe_id
                    ORDER BY sort_order, created_at
                    """
                ),
                {"cafe_id": cafe_id},
            )
            .mappings()
            .all()
        )
        return [ImageItem.model_validate(dict(row)) for row in rows]

    def create_image(
        self, cafe_id: UUID, data: ImageWrite, actor: AdminUser
    ) -> ImageItem:
        self.get_cafe(cafe_id)
        if data.is_cover:
            self.session.execute(
                text("UPDATE cafe_images SET is_cover=false WHERE cafe_id=:cafe_id"),
                {"cafe_id": cafe_id},
            )
        image_id = self.session.scalar(
            text(
                """
                INSERT INTO cafe_images (
                    cafe_id, image_url, source_type, caption, is_cover, sort_order
                ) VALUES (
                    :cafe_id, :image_url, :source_type, :caption, :is_cover, :sort_order
                ) RETURNING image_id
                """
            ),
            {"cafe_id": cafe_id, **data.model_dump(mode="json")},
        )
        self._audit(actor.id, "create", "cafe_image", image_id)
        self.session.commit()
        return next(item for item in self.list_images(cafe_id) if item.id == image_id)

    def update_image(
        self, cafe_id: UUID, image_id: UUID, data: ImageWrite, actor: AdminUser
    ) -> ImageItem:
        if data.is_cover:
            self.session.execute(
                text("UPDATE cafe_images SET is_cover=false WHERE cafe_id=:cafe_id"),
                {"cafe_id": cafe_id},
            )
        result = self.session.execute(
            text(
                """
                UPDATE cafe_images SET image_url=:image_url, source_type=:source_type,
                    caption=:caption, is_cover=:is_cover, sort_order=:sort_order
                WHERE cafe_id=:cafe_id AND image_id=:image_id
                """
            ),
            {
                "cafe_id": cafe_id,
                "image_id": image_id,
                **data.model_dump(mode="json"),
            },
        )
        if result.rowcount == 0:
            raise AdminNotFoundError("Image not found")
        self._audit(actor.id, "update", "cafe_image", image_id)
        self.session.commit()
        return next(item for item in self.list_images(cafe_id) if item.id == image_id)

    def delete_image(self, cafe_id: UUID, image_id: UUID, actor: AdminUser) -> None:
        result = self.session.execute(
            text(
                "DELETE FROM cafe_images WHERE cafe_id=:cafe_id AND image_id=:image_id"
            ),
            {"cafe_id": cafe_id, "image_id": image_id},
        )
        if result.rowcount == 0:
            raise AdminNotFoundError("Image not found")
        self._audit(actor.id, "delete", "cafe_image", image_id)
        self.session.commit()

    def list_social_links(self, cafe_id: UUID) -> list[SocialLinkItem]:
        self.get_cafe(cafe_id)
        rows = (
            self.session.execute(
                text(
                    """
                    SELECT social_id AS id, platform, url, is_official
                    FROM cafe_social_links WHERE cafe_id=:cafe_id ORDER BY platform
                    """
                ),
                {"cafe_id": cafe_id},
            )
            .mappings()
            .all()
        )
        return [SocialLinkItem.model_validate(dict(row)) for row in rows]

    def create_social_link(
        self, cafe_id: UUID, data: SocialLinkWrite, actor: AdminUser
    ) -> SocialLinkItem:
        self.get_cafe(cafe_id)
        try:
            social_id = self.session.scalar(
                text(
                    """
                    INSERT INTO cafe_social_links (
                        cafe_id, platform, url, is_official
                    ) VALUES (:cafe_id, :platform, :url, :is_official)
                    RETURNING social_id
                    """
                ),
                {"cafe_id": cafe_id, **data.model_dump(mode="json")},
            )
            self._audit(actor.id, "create", "social_link", social_id)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError("Platform already exists for this cafe") from error
        return next(
            item for item in self.list_social_links(cafe_id) if item.id == social_id
        )

    def update_social_link(
        self,
        cafe_id: UUID,
        social_id: UUID,
        data: SocialLinkWrite,
        actor: AdminUser,
    ) -> SocialLinkItem:
        try:
            result = self.session.execute(
                text(
                    """
                    UPDATE cafe_social_links
                    SET platform=:platform, url=:url, is_official=:is_official
                    WHERE cafe_id=:cafe_id AND social_id=:social_id
                    """
                ),
                {
                    "cafe_id": cafe_id,
                    "social_id": social_id,
                    **data.model_dump(mode="json"),
                },
            )
            if result.rowcount == 0:
                raise AdminNotFoundError("Social link not found")
            self._audit(actor.id, "update", "social_link", social_id)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError("Platform already exists for this cafe") from error
        return next(
            item for item in self.list_social_links(cafe_id) if item.id == social_id
        )

    def delete_social_link(
        self, cafe_id: UUID, social_id: UUID, actor: AdminUser
    ) -> None:
        result = self.session.execute(
            text(
                """
                DELETE FROM cafe_social_links
                WHERE cafe_id=:cafe_id AND social_id=:social_id
                """
            ),
            {"cafe_id": cafe_id, "social_id": social_id},
        )
        if result.rowcount == 0:
            raise AdminNotFoundError("Social link not found")
        self._audit(actor.id, "delete", "social_link", social_id)
        self.session.commit()

    def replace_opening_hours(
        self, cafe_id: UUID, items: list[OpeningHourWrite], actor: AdminUser
    ) -> list[OpeningHourWrite]:
        self.get_cafe(cafe_id)
        if len({item.day_of_week for item in items}) != len(items):
            raise AdminConflictError("day_of_week must be unique")
        self.session.execute(
            text("DELETE FROM opening_hours WHERE cafe_id=:cafe_id"),
            {"cafe_id": cafe_id},
        )
        for item in items:
            self.session.execute(
                text(
                    """
                    INSERT INTO opening_hours (
                        cafe_id, day_of_week, open_time, close_time, is_closed
                    ) VALUES (
                        :cafe_id, :day_of_week, :open_time, :close_time, :is_closed
                    )
                    """
                ),
                {"cafe_id": cafe_id, **item.model_dump()},
            )
        self._audit(actor.id, "replace", "opening_hours", cafe_id)
        self.session.commit()
        return items

    def list_amenities(self) -> list[AmenityItem]:
        rows = (
            self.session.execute(
                text(
                    """
                    SELECT amenity_id AS id, name, icon, description
                    FROM amenities ORDER BY name
                    """
                )
            )
            .mappings()
            .all()
        )
        return [AmenityItem.model_validate(dict(row)) for row in rows]

    def create_amenity(self, data: AmenityWrite) -> AmenityItem:
        try:
            amenity_id = self.session.scalar(
                text(
                    """
                    INSERT INTO amenities (name, icon, description)
                    VALUES (:name, :icon, :description) RETURNING amenity_id
                    """
                ),
                data.model_dump(),
            )
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError("Amenity name already exists") from error
        return next(item for item in self.list_amenities() if item.id == amenity_id)

    def update_amenity(self, amenity_id: UUID, data: AmenityWrite) -> AmenityItem:
        result = self.session.execute(
            text(
                """
                UPDATE amenities SET name=:name, icon=:icon, description=:description
                WHERE amenity_id=:amenity_id
                """
            ),
            {"amenity_id": amenity_id, **data.model_dump()},
        )
        if result.rowcount == 0:
            raise AdminNotFoundError("Amenity not found")
        self.session.commit()
        return next(item for item in self.list_amenities() if item.id == amenity_id)

    def replace_amenities(
        self, cafe_id: UUID, items: list[AmenityAssignment], actor: AdminUser
    ) -> list[AmenityAssignment]:
        self.get_cafe(cafe_id)
        if len({item.amenity_id for item in items}) != len(items):
            raise AdminConflictError("amenity_id must be unique")
        self.session.execute(
            text("DELETE FROM cafe_amenities WHERE cafe_id=:cafe_id"),
            {"cafe_id": cafe_id},
        )
        for item in items:
            self.session.execute(
                text(
                    """
                    INSERT INTO cafe_amenities (
                        cafe_id, amenity_id, available, notes
                    ) VALUES (:cafe_id, :amenity_id, :available, :notes)
                    """
                ),
                {"cafe_id": cafe_id, **item.model_dump()},
            )
        self._audit(actor.id, "replace", "cafe_amenities", cafe_id)
        self.session.commit()
        return items

    def list_vibes(self) -> list[VibeTag]:
        rows = (
            self.session.execute(
                text(
                    """
                    SELECT vibe_tag_id AS id, code, name, description
                    FROM vibe_tags ORDER BY code
                    """
                )
            )
            .mappings()
            .all()
        )
        return [VibeTag.model_validate(dict(row)) for row in rows]

    def replace_vibes(
        self, cafe_id: UUID, items: list[VibeScore], actor: AdminUser
    ) -> list[VibeScore]:
        self.get_cafe(cafe_id)
        if len({item.vibe_tag_id for item in items}) != len(items):
            raise AdminConflictError("vibe_tag_id must be unique")
        self.session.execute(
            text("DELETE FROM cafe_vibe_scores WHERE cafe_id=:cafe_id"),
            {"cafe_id": cafe_id},
        )
        for item in items:
            self.session.execute(
                text(
                    """
                    INSERT INTO cafe_vibe_scores (
                        cafe_id, vibe_tag_id, score, source
                    ) VALUES (:cafe_id, :vibe_tag_id, :score, :source)
                    """
                ),
                {"cafe_id": cafe_id, **item.model_dump()},
            )
        self._audit(actor.id, "replace", "cafe_vibes", cafe_id)
        self.session.commit()
        return items

    def import_cafes(
        self, items: list[CafeAdminWrite], actor: AdminUser
    ) -> list[CafeAdmin]:
        try:
            ids: list[UUID] = []
            for item in items:
                ids.append(self._insert_cafe(item, actor))
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise AdminConflictError(
                "Import rolled back because a slug already exists"
            ) from error
        return [self.get_cafe(cafe_id) for cafe_id in ids]

    def _audit(
        self, actor_id: UUID, action: str, entity_type: str, entity_id: UUID | None
    ) -> None:
        if entity_id is None:
            return
        self.session.execute(
            text(
                """
                INSERT INTO admin_audit_log (
                    actor_id, action, entity_type, entity_id, created_at
                ) VALUES (:actor_id, :action, :entity_type, :entity_id, :created_at)
                """
            ),
            {
                "actor_id": actor_id,
                "action": action,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "created_at": datetime.now(UTC),
            },
        )
