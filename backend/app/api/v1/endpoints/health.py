from fastapi import APIRouter, status
from backend.app.models.health import HealthResponse
from backend.app.services.health_service import health_service

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Service Health Check",
    description="Returns current service operational status, component readiness, and metadata.",
)
def get_health() -> HealthResponse:
    """Check application health status and subsystem telemetry."""
    return health_service.get_system_health()

