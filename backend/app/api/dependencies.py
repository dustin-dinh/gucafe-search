from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings, get_settings
from app.core.security import InvalidTokenError, decode_access_token
from app.db.session import create_session_factory
from app.repositories.admin_repository import PostgresAdminRepository
from app.repositories.cafe_repository import CafeRepository
from app.repositories.mock_cafe_repository import MockCafeRepository
from app.repositories.postgres_cafe_repository import PostgresCafeRepository
from app.schemas.admin import AdminUser
from app.services.cafe_service import CafeService

bearer = HTTPBearer(auto_error=False)


@lru_cache
def get_mock_repository() -> MockCafeRepository:
    return MockCafeRepository()


def get_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[CafeRepository]:
    if settings.data_source == "mock":
        yield get_mock_repository()
        return
    if not settings.database_url:
        raise RuntimeError("DATABASE_URL is required when DATA_SOURCE=postgres")
    with create_session_factory(settings.database_url)() as session:
        yield PostgresCafeRepository(session)


def get_cafe_service(
    repository: Annotated[CafeRepository, Depends(get_repository)],
) -> CafeService:
    return CafeService(repository)


def get_admin_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[PostgresAdminRepository]:
    if not settings.database_url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin database is not configured.",
        )
    with create_session_factory(settings.database_url)() as session:
        yield PostgresAdminRepository(session)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
    repository: Annotated[PostgresAdminRepository, Depends(get_admin_repository)],
) -> AdminUser:
    if credentials is None or credentials.scheme.casefold() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        user_id = decode_access_token(credentials.credentials, settings)
    except InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
    stored = repository.get_user_by_id(user_id)
    if not stored or not stored.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is unavailable.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return AdminUser.model_validate(stored.model_dump())


def require_admin(
    user: Annotated[AdminUser, Depends(get_current_user)],
) -> AdminUser:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required.",
        )
    return user
