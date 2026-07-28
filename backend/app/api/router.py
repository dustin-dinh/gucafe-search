from fastapi import APIRouter

from app.api.routes import admin, auth, cafes, health

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(cafes.router)
api_router.include_router(auth.router)
api_router.include_router(admin.router)
