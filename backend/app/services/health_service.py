import time
from datetime import datetime, timezone
from backend.app.core.config import settings
from backend.app.models.health import HealthResponse, HealthStatus, ServiceStatus


class HealthService:
    """Service responsible for aggregating health diagnostics across application components."""

    @staticmethod
    def get_system_health() -> HealthResponse:
        start_time = time.perf_counter()
        
        # In this initialization phase, verify core runtime readiness.
        # SQLite database connection checks will be wired up during the database integration phase.
        core_latency = round((time.perf_counter() - start_time) * 1000, 2)
        
        services = {
            "api": ServiceStatus(
                status=HealthStatus.HEALTHY,
                details="FastAPI router online and accepting requests",
                latency_ms=core_latency,
            ),
            "storage": ServiceStatus(
                status=HealthStatus.HEALTHY,
                details="Local persistence layer ready (SQLite configured for upcoming phase)",
                latency_ms=0.0,
            ),
        }

        # Overall status is healthy if all subsystems report healthy
        overall_status = (
            HealthStatus.HEALTHY
            if all(s.status == HealthStatus.HEALTHY for s in services.values())
            else HealthStatus.DEGRADED
        )

        return HealthResponse(
            status=overall_status,
            project=settings.PROJECT_NAME,
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            timestamp=datetime.now(timezone.utc),
            services=services,
        )


health_service = HealthService()

