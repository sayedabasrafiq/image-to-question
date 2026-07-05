from functools import lru_cache

from app.application.services.ocr_service import OCRService
from app.application.use_cases.health_check import HealthCheckUseCase
from app.core.config import get_settings
from app.infrastructure.database.session import Database
from app.infrastructure.repositories.health_repository import SqlAlchemyHealthRepository


@lru_cache
def get_database() -> Database:
    return Database(get_settings())


def get_health_check_use_case() -> HealthCheckUseCase:
    database = get_database()
    repository = SqlAlchemyHealthRepository(database)
    return HealthCheckUseCase(repository)


@lru_cache
def get_ocr_service() -> OCRService:
    return OCRService()
