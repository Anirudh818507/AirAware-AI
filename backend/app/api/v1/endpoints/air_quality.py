from fastapi import APIRouter, Query, status

from backend.app.models.air_quality import AirQualityResponse
from backend.app.services.air_quality_service import air_quality_service

router = APIRouter(tags=["Air Quality"])


@router.get(
    "/air-quality",
    response_model=AirQualityResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Live Air Quality Telemetry",
    description=(
        "Retrieves current criteria air pollutant concentrations (PM2.5, PM10, CO, NO2, "
        "SO2, O3) and calculated air quality indices (European AQI, US AQI) for the given "
        "geographic coordinates using Open-Meteo atmospheric models and CAMS reanalysis."
    ),
)
async def get_air_quality(
    latitude: float = Query(
        ...,
        ge=-90.0,
        le=90.0,
        description="Geographic latitude coordinate in decimal degrees (-90.0 to 90.0)",
        examples=[28.6139],
    ),
    longitude: float = Query(
        ...,
        ge=-180.0,
        le=180.0,
        description="Geographic longitude coordinate in decimal degrees (-180.0 to 180.0)",
        examples=[77.2090],
    ),
) -> AirQualityResponse:
    """
    Fetch live criteria air pollutants and atmospheric model estimates for specified coordinates.
    """
    return await air_quality_service.get_current_air_quality(
        latitude=latitude,
        longitude=longitude,
    )

