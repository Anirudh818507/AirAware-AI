from typing import Optional
from pydantic import BaseModel, Field


class Coordinates(BaseModel):
    """Geographic coordinates requested by user."""

    latitude: float = Field(
        ...,
        description="Requested latitude (-90.0 to 90.0)",
        examples=[28.6139],
    )
    longitude: float = Field(
        ...,
        description="Requested longitude (-180.0 to 180.0)",
        examples=[77.2090],
    )


class GridCoordinates(BaseModel):
    """Atmospheric simulation model grid coordinates."""

    latitude: Optional[float] = Field(
        None,
        description="Model grid latitude used for numerical interpolation",
    )
    longitude: Optional[float] = Field(
        None,
        description="Model grid longitude used for numerical interpolation",
    )
    elevation: Optional[float] = Field(
        None,
        description="Model surface elevation in meters above sea level",
    )


class PollutantReadings(BaseModel):
    """
    Concentrations of primary criteria air pollutants.
    
    IMPORTANT: Values represent numerical atmospheric model estimates and
    spatial reanalysis from Open-Meteo / CAMS, not direct sensor readings.
    Missing values are explicitly set to null.
    """

    pm2_5: Optional[float] = Field(
        None,
        description="Fine particulate matter with aerodynamic diameter ≤ 2.5 μm",
    )
    pm10: Optional[float] = Field(
        None,
        description="Coarse particulate matter with aerodynamic diameter ≤ 10 μm",
    )
    carbon_monoxide: Optional[float] = Field(
        None,
        description="Carbon monoxide (CO) concentration",
    )
    nitrogen_dioxide: Optional[float] = Field(
        None,
        description="Nitrogen dioxide (NO2) concentration",
    )
    sulphur_dioxide: Optional[float] = Field(
        None,
        description="Sulphur dioxide (SO2) concentration",
    )
    ozone: Optional[float] = Field(
        None,
        description="Ground-level ozone (O3) concentration",
    )


class AirQualityIndices(BaseModel):
    """
    Calculated Air Quality Indices.
    
    IMPORTANT DISCLAIMER:
    - european_aqi follows the European Air Quality Index (EAQI) scale.
    - us_aqi follows the United States Environmental Protection Agency (US EPA) scale.
    - Neither of these should be confused with or labeled as the Indian Central 
      Pollution Control Board (CPCB) National Air Quality Index (NAQI).
    """

    european_aqi: Optional[int] = Field(
        None,
        description="European Air Quality Index (EAQI)",
    )
    us_aqi: Optional[int] = Field(
        None,
        description="United States EPA Air Quality Index (US AQI)",
    )


class AirQualityUnits(BaseModel):
    """Measurement units for returned pollutants and indices."""

    pm2_5: str = Field(default="μg/m³", description="Unit for PM2.5")
    pm10: str = Field(default="μg/m³", description="Unit for PM10")
    carbon_monoxide: str = Field(default="μg/m³", description="Unit for Carbon Monoxide")
    nitrogen_dioxide: str = Field(default="μg/m³", description="Unit for Nitrogen Dioxide")
    sulphur_dioxide: str = Field(default="μg/m³", description="Unit for Sulphur Dioxide")
    ozone: str = Field(default="μg/m³", description="Unit for Ozone")
    european_aqi: str = Field(default="EAQI", description="Index scale unit for European AQI")
    us_aqi: str = Field(default="USAQI", description="Index scale unit for US AQI")


class AttributionInfo(BaseModel):
    """Provenance, methodology disclosure, and regulatory disclaimers."""

    provider: str = Field(
        default="Open-Meteo Air Quality API",
        description="Data service provider",
    )
    data_source: str = Field(
        default="Copernicus Atmosphere Monitoring Service (CAMS) & Global Atmospheric Models",
        description="Underlying atmospheric model and spatial reanalysis provider",
    )
    license: str = Field(
        default="CC BY 4.0",
        description="Data distribution license",
    )
    is_model_estimate: bool = Field(
        default=True,
        description=(
            "True if values are derived from numerical weather/atmospheric prediction "
            "and spatial reanalysis rather than direct ground station measurements."
        ),
    )
    disclaimer: str = Field(
        default=(
            "Values provided are spatial atmospheric model estimates and numerical simulations, "
            "not physical ground monitoring station observations. European AQI and US AQI follow "
            "their respective regional methodologies and must NOT be interpreted as Indian Central "
            "Pollution Control Board (CPCB) National AQI (NAQI) values."
        ),
        description="Scientific and regulatory usage notice",
    )


class AirQualityResponse(BaseModel):
    """Consolidated live air quality response payload."""

    coordinates: Coordinates = Field(
        ...,
        description="Requested geographic coordinates",
    )
    grid_coordinates: Optional[GridCoordinates] = Field(
        None,
        description="Provider atmospheric model grid cell coordinates and surface elevation",
    )
    timestamp: str = Field(
        ...,
        description="Observation or model valid timestamp (ISO 8601)",
    )
    timezone: Optional[str] = Field(
        None,
        description="Identified local timezone for the coordinates",
    )
    timezone_abbreviation: Optional[str] = Field(
        None,
        description="Local timezone abbreviation",
    )
    utc_offset_seconds: Optional[int] = Field(
        None,
        description="UTC offset in seconds",
    )
    pollutants: PollutantReadings = Field(
        ...,
        description="Criteria air pollutant concentrations",
    )
    indices: AirQualityIndices = Field(
        ...,
        description="Standardized AQI values (European AQI and US EPA AQI)",
    )
    units: AirQualityUnits = Field(
        ...,
        description="Measurement units for all reported pollutants and indices",
    )
    attribution: AttributionInfo = Field(
        default_factory=AttributionInfo,
        description="Attribution, model classification, and regulatory disclaimers",
    )

