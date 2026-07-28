from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_admin_repository, require_admin
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, verify_password
from app.repositories.admin_repository import PostgresAdminRepository
from app.schemas.admin import AdminLoginRequest, AdminLoginResponse, AdminUser

router = APIRouter(prefix="/auth/admin", tags=["admin-auth"])


@router.post("/login", response_model=AdminLoginResponse)
def login(
    payload: AdminLoginRequest,
    repository: Annotated[PostgresAdminRepository, Depends(get_admin_repository)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AdminLoginResponse:
    user = repository.get_user_by_email(payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa.",
        )
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản không có quyền quản trị.",
        )
    try:
        token, expires_in = create_access_token(user.id, settings)
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin authentication is not configured.",
        ) from error
    repository.record_login(user.id)
    return AdminLoginResponse(
        access_token=token,
        expires_in=expires_in,
        user=AdminUser.model_validate(user.model_dump()),
    )


@router.get("/me", response_model=AdminUser)
def me(user: Annotated[AdminUser, Depends(require_admin)]) -> AdminUser:
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(_: Annotated[AdminUser, Depends(require_admin)]) -> None:
    # Stateless JWT: the client removes its token; server-side revocation is not used.
    return None
