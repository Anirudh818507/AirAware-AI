from fastapi import APIRouter, status

from backend.app.models.daily_routine import (
    DailyRoutineRequest,
    DailyRoutineResponse,
)
from backend.app.services.daily_routine_service import (
    daily_routine_service,
)

router = APIRouter(tags=["Daily Routine"])


@router.post(
    "/routine/generate",
    response_model=DailyRoutineResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Personalized Daily Routine",
    description=(
        "Generates air-quality-aware daily routine recommendations using live "
        "atmospheric telemetry, user profile context, and practical indoor alternatives."
    ),
)
async def generate_daily_routine(
    request: DailyRoutineRequest,
) -> DailyRoutineResponse:
    """
    Generate an environmental activity routine optimized against current air quality conditions.
    """
    return await daily_routine_service.generate_routine(request)
