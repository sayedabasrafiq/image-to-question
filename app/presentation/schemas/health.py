from enum import StrEnum

from pydantic import BaseModel


class HealthStatusSchema(StrEnum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"


class ComponentHealthSchema(BaseModel):
    status: HealthStatusSchema
    message: str | None = None


class HealthResponseSchema(BaseModel):
    status: HealthStatusSchema
    api: ComponentHealthSchema
    database: ComponentHealthSchema
