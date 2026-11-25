from typing import List, Optional
from pydantic import BaseModel, Field


class OutdoorAirContext(BaseModel):
    """
    Snapshot of outdoor atmospheric telemetry evaluated for travel exposure.
    IMPORTANT: Telemetry represents Open-Meteo spatial numerical model estimates
    and reanalysis, NOT physical monitoring-station readings. The AQI follows
    the US EPA scale, which differs in methodology and breakpoints from the
    Indian Central Pollution Control Board (CPCB) National AQI (NAQI).
    """

    aqi_scale: str = Field(
        default="US EPA AQI",
        description="Explicit Air Quality Index scale used (US EPA AQI, NOT Indian CPCB NAQI)",
    )
    aqi_value: Optional[int] = Field(
        None,
        description=(
            "Outdoor US EPA AQI score from Open-Meteo model estimates. "
            "Serves as the sole authoritative exposure-classification metric."
        ),
    )
    pm2_5: Optional[float] = Field(
        None,
        description="Fine particulate matter PM2.5 in μg/m³ (informational context; required for data completeness)",
    )
    pm10: Optional[float] = Field(
        None,
        description="Coarse particulate matter PM10 in μg/m³ (informational context)",
    )
    ozone: Optional[float] = Field(
        None,
        description="Ground-level ozone in μg/m³ (informational context)",
    )
    nitrogen_dioxide: Optional[float] = Field(
        None,
        description="Nitrogen dioxide in μg/m³ (informational context)",
    )
    carbon_monoxide: Optional[float] = Field(
        None,
        description="Carbon monoxide in μg/m³ (informational context)",
    )
    sulphur_dioxide: Optional[float] = Field(
        None,
        description="Sulphur dioxide in μg/m³ (informational context)",
    )
    timestamp: str = Field(
        ...,
        description="Observation timestamp from atmospheric service",
    )
    is_model_estimate: bool = Field(
        default=True,
        description="Indicates spatial numerical model estimate rather than ground monitoring station observation",
    )
    is_data_complete: bool = Field(
        default=True,
        description="False if key telemetry (us_aqi or pm2_5) was missing or unobserved",
    )


class SustainableAlternativesRequest(BaseModel):
    """Request payload to evaluate sustainable activity and travel alternatives."""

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
    activity_type: Optional[str] = Field(
        default="commute",
        max_length=50,
        description="e.g. commute, errand, shopping, leisure_trip, daily_travel",
    )
    current_mode: Optional[str] = Field(
        default="solo_car",
        max_length=50,
        description="Current planned mode: solo_car, ride_hailing_cab, motorcycle_scooter, delivery_service, walking_biking",
    )
    distance_km: Optional[float] = Field(
        default=5.0,
        ge=0.1,
        le=500.0,
        description="Approximate travel distance in kilometers",
    )
    urgency: Optional[str] = Field(
        default="normal",
        max_length=30,
        description="flexibility level: flexible, normal, or urgent",
    )
    user_context: Optional[str] = Field(
        default=None,
        max_length=100,
        description="e.g. traveling with luggage, carrying groceries, solo commuter",
    )
    health_sensitivities: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Optional health considerations (e.g. asthma, senior). Never logged or persisted.",
    )


class AlternativeOption(BaseModel):
    """Specific lower-pollution alternative with qualitative trade-offs."""

    title: str = Field(
        ...,
        description="Name of the sustainable alternative",
    )
    category: str = Field(
        ...,
        description=(
            "Modal category: public_transit | active_mobility | carpool_shared | "
            "micro_mobility_electric | trip_consolidation | digital_remote"
        ),
    )
    emission_reduction_tier: str = Field(
        ...,
        description="Qualitative emission reduction: high_reduction | moderate_reduction | low_reduction",
    )
    exposure_concern_level: str = Field(
        ...,
        description=(
            "Deterministic exposure concern: lower_exposure_concern | caution_advised | avoid_outdoor_exertion. "
            "Solely determined by the deterministic engine."
        ),
    )
    suitability_reason: str = Field(
        ...,
        description="Realistic explanation of why this alternative fits the user context",
    )
    environmental_benefit: str = Field(
        ...,
        description="Qualitative reduction in tailpipe emissions and congestion (no fabricated numbers)",
    )
    practical_tradeoffs: str = Field(
        ...,
        description="Realistic relative considerations: station access, schedule dependence, comfort",
    )


class SustainableAlternativesResponse(BaseModel):
    """Qualitative sustainable alternatives and exposure guidance."""

    outdoor_context: OutdoorAirContext = Field(
        ...,
        description="Snapshot of outdoor atmospheric telemetry evaluated for this assessment",
    )
    trip_summary: str = Field(
        ...,
        description="Overview of planned mode versus ambient atmospheric conditions",
    )
    overall_exposure_concern: str = Field(
        ...,
        description=(
            "Deterministic qualitative exposure concern: lower_exposure_concern | caution_advised | avoid_outdoor_exertion. "
            "Solely determined by the deterministic engine based on US EPA AQI."
        ),
    )
    recommended_mode_category: str = Field(
        ...,
        description=(
            "Deterministic recommended modal category: enclosed_public_transit | active_green_travel | "
            "shared_clean_mobility | remote_or_consolidate. Solely determined by the deterministic engine."
        ),
    )
    alternatives: List[AlternativeOption] = Field(
        ...,
        description="Structured list of 2 to 4 practical sustainable alternatives",
    )
    immediate_eco_action: str = Field(
        ...,
        description="Tactical lower-pollution action for today's trip",
    )
    disclaimer: str = Field(
        default=(
            "Recommendations provide qualitative environmental guidance based on Open-Meteo spatial "
            "atmospheric model estimates, NOT physical ground monitoring-station readings or clinical medical "
            "safety determinations. The overall exposure category is determined authoritatively by the computed "
            "US EPA AQI for the current model interval; individual pollutant concentrations are informational only, "
            "as regulatory standards rely on specific multi-hour averaging periods. Outdoor AQI reflects the US EPA "
            "scale (NOT Indian CPCB NAQI). Enclosed transit provides a physical barrier against direct roadway emissions; "
            "vehicle cabin air filtration cannot be verified without onboard sensors. Masks do not eliminate exposure "
            "risk, do not filter gaseous pollutants, and never justify reclassifying an unsafe travel mode as safe."
        ),
        description="Scientific, regulatory, and sensor limitation notice",
    )
    ai_provider: str = Field(
        default="Google Gemini",
        description="Engine used: Google Gemini or Deterministic Sustainability Engine",
    )
    is_fallback: bool = Field(
        default=False,
        description="True if deterministic rule-based fallback was used for explanatory content",
    )