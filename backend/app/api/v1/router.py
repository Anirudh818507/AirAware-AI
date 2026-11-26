from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    ai_assistant,
    air_quality,
    daily_routine,
    health,
    impact_tracker,
    indoor_advisor,
    sustainable_alternatives,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(air_quality.router)
api_router.include_router(ai_assistant.router)
api_router.include_router(daily_routine.router)
api_router.include_router(indoor_advisor.router)
api_router.include_router(sustainable_alternatives.router)
api_router.include_router(impact_tracker.router)
