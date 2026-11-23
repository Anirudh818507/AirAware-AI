from fastapi import APIRouter
from backend.app.api.v1.endpoints import air_quality, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(air_quality.router)

