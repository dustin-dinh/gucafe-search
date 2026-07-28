import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.api.routes.health import health
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.services.cafe_service import CafeNotFoundError

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging(settings.log_level)
    logging.getLogger(__name__).info(
        "Starting %s version=%s environment=%s data_source=%s",
        settings.app_name,
        settings.app_version,
        settings.app_env,
        settings.data_source,
    )
    yield


app = FastAPI(
    title="GuCafe Finder API",
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type"],
)
app.add_api_route("/health", health, methods=["GET"], tags=["health"])
app.include_router(api_router)


@app.exception_handler(CafeNotFoundError)
async def cafe_not_found(_: Request, __: CafeNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "CAFE_NOT_FOUND",
                "message": "Không tìm thấy quán cafe.",
            }
        },
    )
