from app.domain.entities.health import (
    ComponentHealth,
    HealthReport,
    HealthStatus,
)
from app.domain.interfaces.health_repository import HealthRepository


class HealthCheckUseCase:
    def __init__(self, health_repository: HealthRepository) -> None:
        self._health_repository = health_repository

    def execute(self) -> HealthReport:
        api_health = ComponentHealth(
            status=HealthStatus.HEALTHY,
            message="API is running",
        )
        database_health = self._health_repository.check_database()

        overall_status = (
            HealthStatus.HEALTHY
            if api_health.status == HealthStatus.HEALTHY
            and database_health.status == HealthStatus.HEALTHY
            else HealthStatus.UNHEALTHY
        )

        return HealthReport(
            status=overall_status,
            api=api_health,
            database=database_health,
        )
