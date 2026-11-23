from typing import Any, Dict, Optional
import httpx
from fastapi import status

from backend.app.core.config import settings
from backend.app.core.errors import AppException
from backend.app.models.air_quality import (
    AirQualityIndices,
    AirQualityResponse,
    AirQualityUnits,
    AttributionInfo,
    Coordinates,
    GridCoordinates,
    PollutantReadings,
)


class AirQualityService:
    """
    Service responsible for interacting with the Open-Meteo Air Quality API
    and returning structured, validated air quality telemetry.
    """

    def __init__(self, client: Optional[httpx.AsyncClient] = None):
        """
        Initialize service with an optional existing httpx.AsyncClient.
        Useful for dependency injection and testing.
        """
        self._client = client

    async def get_current_air_quality(
        self, latitude: float, longitude: float
    ) -> AirQualityResponse:
        """
        Fetches current criteria air pollutants and AQI indices for the specified coordinates.

        :param latitude: Geographic latitude (-90.0 to 90.0)
        :param longitude: Geographic longitude (-180.0 to 180.0)
        :return: Standardized AirQualityResponse
        :raises AppException: When upstream is unavailable, times out, or returns invalid data
        """
        params: Dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,"
                "sulphur_dioxide,ozone,european_aqi,us_aqi"
            ),
            "timezone": "auto",
        }

        try:
            # If an injected client is provided (e.g. in tests), use it; otherwise create one.
            if self._client:
                response = await self._client.get(
                    settings.OPEN_METEO_AIR_QUALITY_URL,
                    params=params,
                    timeout=settings.AIR_QUALITY_TIMEOUT_SECONDS,
                )
            else:
                async with httpx.AsyncClient(
                    timeout=settings.AIR_QUALITY_TIMEOUT_SECONDS
                ) as client:
                    response = await client.get(
                        settings.OPEN_METEO_AIR_QUALITY_URL,
                        params=params,
                    )

            response.raise_for_status()
            data = response.json()

        except httpx.TimeoutException as exc:
            raise AppException(
                message="Upstream air quality service timed out. Please try again later.",
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                error_code="UPSTREAM_TIMEOUT",
                details={"provider": "Open-Meteo"},
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise AppException(
                message=(
                    f"Upstream air quality service returned error status {exc.response.status_code}."
                ),
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="UPSTREAM_SERVICE_ERROR",
                details={
                    "provider": "Open-Meteo",
                    "upstream_status_code": exc.response.status_code,
                },
            ) from exc

        except httpx.RequestError as exc:
            raise AppException(
                message="Failed to connect to external air quality provider.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="UPSTREAM_CONNECTION_ERROR",
                details={"provider": "Open-Meteo"},
            ) from exc

        except Exception as exc:
            raise AppException(
                message="Failed to parse external air quality response.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="UPSTREAM_PARSE_ERROR",
                details={"provider": "Open-Meteo"},
            ) from exc

        # Validate that 'current' telemetry payload exists
        current = data.get("current")
        if not isinstance(current, dict) or not current.get("time"):
            raise AppException(
                message="Current air quality telemetry unavailable for the requested coordinates.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="DATA_UNAVAILABLE",
                details={"coordinates": {"latitude": latitude, "longitude": longitude}},
            )

        # Extract current measurement units or use defaults
        units_raw = data.get("current_units", {})
        units = AirQualityUnits(
            pm2_5=units_raw.get("pm2_5", "μg/m³"),
            pm10=units_raw.get("pm10", "μg/m³"),
            carbon_monoxide=units_raw.get("carbon_monoxide", "μg/m³"),
            nitrogen_dioxide=units_raw.get("nitrogen_dioxide", "μg/m³"),
            sulphur_dioxide=units_raw.get("sulphur_dioxide", "μg/m³"),
            ozone=units_raw.get("ozone", "μg/m³"),
            european_aqi=units_raw.get("european_aqi", "EAQI"),
            us_aqi=units_raw.get("us_aqi", "USAQI"),
        )

        # Helper to safely parse float or return None
        def to_optional_float(val: Any) -> Optional[float]:
            if val is None:
                return None
            try:
                return float(val)
            except (ValueError, TypeError):
                return None

        # Helper to safely parse int or return None
        def to_optional_int(val: Any) -> Optional[int]:
            if val is None:
                return None
            try:
                return int(round(float(val)))
            except (ValueError, TypeError):
                return None

        pollutants = PollutantReadings(
            pm2_5=to_optional_float(current.get("pm2_5")),
            pm10=to_optional_float(current.get("pm10")),
            carbon_monoxide=to_optional_float(current.get("carbon_monoxide")),
            nitrogen_dioxide=to_optional_float(current.get("nitrogen_dioxide")),
            sulphur_dioxide=to_optional_float(current.get("sulphur_dioxide")),
            ozone=to_optional_float(current.get("ozone")),
        )

        indices = AirQualityIndices(
            european_aqi=to_optional_int(current.get("european_aqi")),
            us_aqi=to_optional_int(current.get("us_aqi")),
        )

        grid_coordinates = GridCoordinates(
            latitude=to_optional_float(data.get("latitude")),
            longitude=to_optional_float(data.get("longitude")),
            elevation=to_optional_float(data.get("elevation")),
        )

        return AirQualityResponse(
            coordinates=Coordinates(latitude=latitude, longitude=longitude),
            grid_coordinates=grid_coordinates,
            timestamp=str(current["time"]),
            timezone=data.get("timezone"),
            timezone_abbreviation=data.get("timezone_abbreviation"),
            utc_offset_seconds=data.get("utc_offset_seconds"),
            pollutants=pollutants,
            indices=indices,
            units=units,
            attribution=AttributionInfo(),
        )


# Global singleton instance
air_quality_service = AirQualityService()

