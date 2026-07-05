from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from app.application.use_cases.health_check import HealthCheckUseCase
from app.core.dependencies import get_health_check_use_case
from app.domain.entities.health import HealthStatus
from app.presentation.schemas.health import (
    ComponentHealthSchema,
    HealthResponseSchema,
    HealthStatusSchema,
)

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponseSchema,
    summary="Health check",
    description="Returns API and database connection health status.",
)
def health_check(
    use_case: HealthCheckUseCase = Depends(get_health_check_use_case),
) -> JSONResponse | HealthResponseSchema:
    report = use_case.execute()

    response = HealthResponseSchema(
        status=HealthStatusSchema(report.status.value),
        api=ComponentHealthSchema(
            status=HealthStatusSchema(report.api.status.value),
            message=report.api.message,
        ),
        database=ComponentHealthSchema(
            status=HealthStatusSchema(report.database.status.value),
            message=report.database.message,
        ),
    )

    http_status = (
        status.HTTP_200_OK
        if report.status == HealthStatus.HEALTHY
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )

    return JSONResponse(
        status_code=http_status,
        content=response.model_dump(),
    )
