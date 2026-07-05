from dataclasses import dataclass
from enum import StrEnum


class HealthStatus(StrEnum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"


@dataclass(frozen=True)
class ComponentHealth:
    status: HealthStatus
    message: str | None = None


@dataclass(frozen=True)
class HealthReport:
    status: HealthStatus
    api: ComponentHealth
    database: ComponentHealth
