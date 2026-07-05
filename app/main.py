from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.dependencies import get_database
from app.presentation.api.routes.health import router as health_router
from app.presentation.api.routes.ocr import router as ocr_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_database()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.include_router(health_router)
    app.include_router(ocr_router)

    return app


app = create_app()
