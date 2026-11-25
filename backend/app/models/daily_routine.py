from typing import List, Optional
from pydantic import BaseModel, Field


class RoutineItem(BaseModel):
    """Specific activity guidance evaluated against current atmospheric conditions."""

    activity: str = Field(
        ...,
        description="User's planned activity or recommended routine task",
    )
    time_of_day: str = Field(
        ...,
        description="General time category (e.g. Morning, Midday, Afternoon, Evening)",
    )
    suitability: str = Field(
        ...,
        description="Suitability rating: safe, moderate, or avoid_outdoor",
    )
    recommendation: str = Field(
        ...,
        description="Actionable guidance tailored to user type and current air quality",
    )
    indoor_alternative: Optional[str] = Field(
        None,
        description="Practical indoor substitution if outdoor activity poses health risks",
    )


class AirQualityBaseline(BaseModel):
    """Snapshot of live atmospheric telemetry used to assess the routine."""

    aqi_scale: str = Field(
        default="US EPA AQI",
        description="Explicit Air Quality Index scale used (US EPA AQI, NOT Indian CPCB NAQI)",
    )
    aqi_value: Optional[int] = Field(
        None,
        description="Index score on the specified scale",
    )
    pm2_5: Optional[float] = Field(
        None,
        description="Fine particulate matter PM2.5 in μg/m³",
    )
    pm10: Optional[float] = Field(
        None,
        description="Coarse particulate matter PM10 in μg/m³",
    )
    timestamp: str = Field(
        ...,
        description="Observation timestamp from atmospheric service",
    )
    is_model_estimate: bool = Field(
        default=True,
        description="Indicates whether telemetry originates from spatial numerical models",
    )


class DailyRoutineRequest(BaseModel):
    """Request payload to generate a personalized air-quality routine."""

    latitude: float = Field(
        ...,
        ge=-90.0,
        le=90.0,
        description="Geographic latitude coordinate (-90.0 to 90.0)",
    )
    longitude: float = Field(
        ...,
        ge=-180.0,
        le=180.0,
        description="Geographic longitude coordinate (-180.0 to 180.0)",
    )
    user_type: Optional[str] = Field(
        default="general",
        max_length=50,
        description="User category (e.g. student, athlete, senior, office_worker, parent)",
    )
    planned_activities: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="List of daily activities to schedule or evaluate (1 to 10 activities)",
    )
    health_sensitivities: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Optional health considerations (e.g. asthma). Never persisted or logged.",
    )


class DailyRoutineResponse(BaseModel):
    """Response containing personalized daily routine recommendations."""

    summary: str = Field(
        ...,
        description="Overall summary assessment of current air quality and activity suitability",
    )
    air_quality_baseline: AirQualityBaseline = Field(
        ...,
        description="Baseline air quality readings used to assess the routine",
    )
    routine_schedule: List[RoutineItem] = Field(
        ...,
        description="Activity-by-activity guidance with time windows and indoor alternatives",
    )
    general_precautions: List[str] = Field(
        ...,
        description="General health and protective measures",
    )
    disclaimer: str = Field(
        default=(
            "Recommendations are based on current spatial atmospheric model estimates and "
            "general diurnal air quality patterns, NOT confirmed future hourly forecasts. "
            "AQI scores follow the US EPA scale and must NOT be interpreted as Indian "
            "Central Pollution Control Board (CPCB) National AQI (NAQI) values."
        ),
        description="Scientific, regulatory, and forecast limitation notice",
    )
    ai_provider: str = Field(
        default="Google Gemini",
        description="Engine used to generate routine: Google Gemini or Deterministic Routine Engine",
    )
    is_fallback: bool = Field(
        default=False,
        description="True if deterministic rule-based fallback was used",
    )
