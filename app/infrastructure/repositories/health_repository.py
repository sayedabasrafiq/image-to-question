from sqlalchemy.exc import SQLAlchemyError

from app.domain.entities.health import ComponentHealth, HealthStatus
from app.domain.interfaces.health_repository import HealthRepository
from app.infrastructure.database.session import Database


class SqlAlchemyHealthRepository(HealthRepository):
    def __init__(self, database: Database) -> None:
        self._database = database

    def check_database(self) -> ComponentHealth:
        try:
            self._database.ping()
            return ComponentHealth(
                status=HealthStatus.HEALTHY,
                message="Database connection is healthy",
            )
        except SQLAlchemyError as exc:
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                message=f"Database connection failed: {exc}",
            )
