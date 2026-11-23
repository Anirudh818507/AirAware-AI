from datetime import datetime, timezone
from enum import Enum
from typing import Dict, Optional
from pydantic import BaseModel, Field


class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ServiceStatus(BaseModel):
    status: HealthStatus
    details: Optional[str] = None
    latency_ms: Optional[float] = None


class HealthResponse(BaseModel):
    status: HealthStatus = Field(..., description="Overall service status")
    project: str = Field(..., description="Project name")
    version: str = Field(..., description="Application semantic version")
    environment: str = Field(..., description="Deployment environment")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="ISO 8601 UTC timestamp of check",
    )
    services: Dict[str, ServiceStatus] = Field(
        default_factory=dict,
        description="Subsystem health status indicators",
    )

