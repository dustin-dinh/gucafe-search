from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import ValidationError

from app.api.dependencies import get_admin_repository, require_admin
from app.core.config import Settings, get_settings
from app.repositories.admin_repository import (
    AdminConflictError,
    AdminNotFoundError,
    PostgresAdminRepository,
)
from app.schemas.admin import (
    AdminUser,
    AmenityAssignments,
    AmenityItem,
    AmenityWrite,
    CafeAdmin,
    CafeAdminList,
    CafeAdminPatch,
    CafeAdminWrite,
    CafeImportRequest,
    CafeImportResponse,
    ImageItem,
    ImageWrite,
    ImportErrorItem,
    OpeningHourWrite,
    SocialLinkItem,
    SocialLinkWrite,
    VibeScores,
    VibeTag,
)

router = APIRouter(prefix="/admin", tags=["admin"])

Admin = Annotated[AdminUser, Depends(require_admin)]
Repository = Annotated[PostgresAdminRepository, Depends(get_admin_repository)]


def _not_found(error: AdminNotFoundError) -> HTTPException:
    return HTTPException(status_code=404, detail=str(error))


def _conflict(error: AdminConflictError) -> HTTPException:
    return HTTPException(status_code=409, detail=str(error))


@router.get("/cafes", response_model=CafeAdminList)
def list_cafes(
    _: Admin,
    repository: Repository,
    q: str | None = None,
    cafe_status: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> CafeAdminList:
    items, total = repository.list_cafes(q, cafe_status, limit, offset)
    return CafeAdminList(items=items, total=total, limit=limit, offset=offset)


@router.post("/cafes", response_model=CafeAdmin, status_code=201)
def create_cafe(
    payload: CafeAdminWrite, user: Admin, repository: Repository
) -> CafeAdmin:
    try:
        return repository.create_cafe(payload, user)
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.get("/cafes/{cafe_id}", response_model=CafeAdmin)
def get_cafe(cafe_id: UUID, _: Admin, repository: Repository) -> CafeAdmin:
    try:
        return repository.get_cafe(cafe_id)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.put("/cafes/{cafe_id}", response_model=CafeAdmin)
def replace_cafe(
    cafe_id: UUID, payload: CafeAdminWrite, user: Admin, repository: Repository
) -> CafeAdmin:
    try:
        return repository.update_cafe(
            cafe_id,
            CafeAdminPatch.model_validate(payload.model_dump()),
            user,
        )
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.patch("/cafes/{cafe_id}", response_model=CafeAdmin)
def update_cafe(
    cafe_id: UUID, payload: CafeAdminPatch, user: Admin, repository: Repository
) -> CafeAdmin:
    try:
        return repository.update_cafe(cafe_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.delete("/cafes/{cafe_id}", response_model=CafeAdmin)
def hide_cafe(cafe_id: UUID, user: Admin, repository: Repository) -> CafeAdmin:
    try:
        return repository.hide_cafe(cafe_id, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.get("/cafes/{cafe_id}/images", response_model=list[ImageItem])
def list_images(cafe_id: UUID, _: Admin, repository: Repository) -> list[ImageItem]:
    try:
        return repository.list_images(cafe_id)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.post("/cafes/{cafe_id}/images", response_model=ImageItem, status_code=201)
def create_image(
    cafe_id: UUID, payload: ImageWrite, user: Admin, repository: Repository
) -> ImageItem:
    try:
        return repository.create_image(cafe_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.patch("/cafes/{cafe_id}/images/{image_id}", response_model=ImageItem)
def update_image(
    cafe_id: UUID,
    image_id: UUID,
    payload: ImageWrite,
    user: Admin,
    repository: Repository,
) -> ImageItem:
    try:
        return repository.update_image(cafe_id, image_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.delete(
    "/cafes/{cafe_id}/images/{image_id}", status_code=204, response_class=Response
)
def delete_image(
    cafe_id: UUID, image_id: UUID, user: Admin, repository: Repository
) -> Response:
    try:
        repository.delete_image(cafe_id, image_id, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    return Response(status_code=204)


@router.get("/cafes/{cafe_id}/social-links", response_model=list[SocialLinkItem])
def list_social_links(
    cafe_id: UUID, _: Admin, repository: Repository
) -> list[SocialLinkItem]:
    try:
        return repository.list_social_links(cafe_id)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.post(
    "/cafes/{cafe_id}/social-links",
    response_model=SocialLinkItem,
    status_code=201,
)
def create_social_link(
    cafe_id: UUID, payload: SocialLinkWrite, user: Admin, repository: Repository
) -> SocialLinkItem:
    try:
        return repository.create_social_link(cafe_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.patch(
    "/cafes/{cafe_id}/social-links/{social_id}",
    response_model=SocialLinkItem,
)
def update_social_link(
    cafe_id: UUID,
    social_id: UUID,
    payload: SocialLinkWrite,
    user: Admin,
    repository: Repository,
) -> SocialLinkItem:
    try:
        return repository.update_social_link(cafe_id, social_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.delete(
    "/cafes/{cafe_id}/social-links/{social_id}",
    status_code=204,
    response_class=Response,
)
def delete_social_link(
    cafe_id: UUID, social_id: UUID, user: Admin, repository: Repository
) -> Response:
    try:
        repository.delete_social_link(cafe_id, social_id, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    return Response(status_code=204)


@router.put("/cafes/{cafe_id}/opening-hours", response_model=list[OpeningHourWrite])
def replace_opening_hours(
    cafe_id: UUID,
    payload: list[OpeningHourWrite],
    user: Admin,
    repository: Repository,
) -> list[OpeningHourWrite]:
    try:
        return repository.replace_opening_hours(cafe_id, payload, user)
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.get("/amenities", response_model=list[AmenityItem])
def list_amenities(_: Admin, repository: Repository) -> list[AmenityItem]:
    return repository.list_amenities()


@router.post("/amenities", response_model=AmenityItem, status_code=201)
def create_amenity(
    payload: AmenityWrite, _: Admin, repository: Repository
) -> AmenityItem:
    try:
        return repository.create_amenity(payload)
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.patch("/amenities/{amenity_id}", response_model=AmenityItem)
def update_amenity(
    amenity_id: UUID, payload: AmenityWrite, _: Admin, repository: Repository
) -> AmenityItem:
    try:
        return repository.update_amenity(amenity_id, payload)
    except AdminNotFoundError as error:
        raise _not_found(error) from error


@router.put("/cafes/{cafe_id}/amenities", response_model=AmenityAssignments)
def replace_amenities(
    cafe_id: UUID,
    payload: AmenityAssignments,
    user: Admin,
    repository: Repository,
) -> AmenityAssignments:
    try:
        return AmenityAssignments(
            items=repository.replace_amenities(cafe_id, payload.items, user)
        )
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.get("/vibes", response_model=list[VibeTag])
def list_vibes(_: Admin, repository: Repository) -> list[VibeTag]:
    return repository.list_vibes()


@router.put("/cafes/{cafe_id}/vibes", response_model=VibeScores)
def replace_vibes(
    cafe_id: UUID, payload: VibeScores, user: Admin, repository: Repository
) -> VibeScores:
    try:
        return VibeScores(items=repository.replace_vibes(cafe_id, payload.items, user))
    except AdminNotFoundError as error:
        raise _not_found(error) from error
    except AdminConflictError as error:
        raise _conflict(error) from error


@router.post("/cafes/import", response_model=CafeImportResponse)
def import_cafes(
    payload: CafeImportRequest,
    user: Admin,
    repository: Repository,
    settings: Annotated[Settings, Depends(get_settings)],
) -> CafeImportResponse:
    if len(payload.items) > settings.admin_import_max_records:
        raise HTTPException(status_code=413, detail="Import exceeds record limit.")
    valid_items: list[CafeAdminWrite] = []
    errors: list[ImportErrorItem] = []
    for index, raw in enumerate(payload.items):
        try:
            valid_items.append(CafeAdminWrite.model_validate(raw))
        except ValidationError as error:
            first = error.errors()[0]
            errors.append(
                ImportErrorItem(
                    index=index,
                    field=".".join(str(part) for part in first["loc"]),
                    message=str(first["msg"]),
                )
            )
    if errors or payload.dry_run:
        return CafeImportResponse(
            valid=len(valid_items),
            invalid=len(errors),
            imported=0,
            errors=errors,
        )
    try:
        imported = repository.import_cafes(valid_items, user)
    except AdminConflictError as error:
        raise _conflict(error) from error
    return CafeImportResponse(
        valid=len(valid_items),
        invalid=0,
        imported=len(imported),
        errors=[],
    )
