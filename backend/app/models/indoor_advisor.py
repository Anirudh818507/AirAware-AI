from typing import List, Optional
from pydantic import BaseModel, Field


class OutdoorAirContext(BaseModel):
    """Snapshot of outdoor atmospheric telemetry evaluated by the indoor advisor."""

    aqi_scale: str = Field(
        default="US EPA AQI",
        description="Explicit Air Quality Index scale used (US EPA AQI, NOT Indian CPCB NAQI)",
    )
    aqi_value: Optional[int] = Field(
        None,
        description="Outdoor Air Quality Index score on the specified scale",
    )
    pm2_5: Optional[float] = Field(
        None,
        description="Fine particulate matter PM2.5 in μg/m³",
    )
    pm10: Optional[float] = Field(
        None,
        description="Coarse particulate matter PM10 in μg/m³",
    )
    ozone: Optional[float] = Field(
        None,
        description="Ground-level ozone in μg/m³",
    )
    nitrogen_dioxide: Optional[float] = Field(
        None,
        description="Nitrogen dioxide in μg/m³",
    )
    timestamp: str = Field(
        ...,
        description="Observation timestamp from atmospheric service",
    )
    is_model_estimate: bool = Field(
        default=True,
        description="Indicates whether telemetry originates from spatial numerical models",
    )


class IndoorAdvisorRequest(BaseModel):
    """Request payload to evaluate qualitative indoor air quality risk and actions."""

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
    room_type: Optional[str] = Field(
        default="general_living_area",
        max_length=50,
        description="Room type under assessment (e.g. bedroom, kitchen, living_room, home_office)",
    )
    ventilation_type: Optional[str] = Field(
        default="natural_windows",
        max_length=50,
        description="Primary ventilation setup (e.g. natural_windows, closed_ac, mechanical_exhaust)",
    )
    has_air_purifier: bool = Field(
        default=False,
        description="Whether an indoor air purifier (e.g. HEPA) is present and operational",
    )
    active_indoor_sources: Optional[List[str]] = Field(
        default_factory=list,
        max_length=10,
        description="List of active indoor emission sources (e.g. cooking, incense, smoking, cleaning_solvents, candles)",
    )
    vulnerable_occupants: Optional[List[str]] = Field(
        default=None,
        max_length=5,
        description="Optional vulnerable occupant categories (e.g. infant, elderly, asthma). Never logged or persisted.",
    )


class VentilationGuidance(BaseModel):
    """Authoritative ventilation advice determined by the deterministic safety engine."""

    window_policy: str = Field(
        ...,
        description=(
            "Deterministic window policy: keep_closed, use_exhaust_fan_targeted, "
            "open_for_fresh_air_optional, or keep_closed_and_filter"
        ),
    )
    recommendation: str = Field(
        ...,
        description="Contextual explanation and instruction for ventilation",
    )
    priority_action: str = Field(
        ...,
        description="Immediate tactical ventilation step with appropriate outdoor infiltration cautions",
    )


class PurifierGuidance(BaseModel):
    """Authoritative air purifier guidance determined by the deterministic safety engine."""

    recommended_mode: str = Field(
        ...,
        description=(
            "Deterministic purifier mode: run_high, run_auto_normal, run_low_optional, "
            "strongly_recommended_to_acquire, or optional"
        ),
    )
    guidance: str = Field(
        ...,
        description="Operating recommendations or acquisition advice tailored to current conditions",
    )


class SourceMitigation(BaseModel):
    """Targeted actions to control and eliminate indoor pollutant sources."""

    priority_controls: List[str] = Field(
        ...,
        description="Prioritized actionable steps to stop or reduce indoor pollution at the source",
    )


class IndoorAdvisorResponse(BaseModel):
    """Qualitative indoor air quality assessment and actionable safety guidance."""

    outdoor_context: OutdoorAirContext = Field(
        ...,
        description="Baseline outdoor atmospheric conditions evaluated for this assessment",
    )
    estimated_indoor_risk: str = Field(
        ...,
        description=(
            "Deterministic qualitative risk rating: low, moderate, high, or critical. "
            "Solely determined by the deterministic safety engine."
        ),
    )
    summary: str = Field(
        ...,
        description="Holistic assessment of indoor air environment and recommended measures",
    )
    ventilation: VentilationGuidance = Field(
        ...,
        description="Authoritative ventilation directives and cautions",
    )
    purifier: PurifierGuidance = Field(
        ...,
        description="Authoritative purifier operating mode and guidance",
    )
    source_mitigation: SourceMitigation = Field(
        ...,
        description="Direct indoor source control actions",
    )
    general_tips: List[str] = Field(
        ...,
        description="General indoor environmental health tips",
    )
    disclaimer: str = Field(
        default=(
            "This advisor provides software-only qualitative risk assessments based on "
            "spatial outdoor atmospheric model estimates and user-reported conditions. "
            "No indoor sensors or direct indoor measurements are used. "
            "Outdoor AQI reflects the US EPA scale, NOT Indian CPCB NAQI."
        ),
        description="Scientific, regulatory, and sensor limitation notice",
    )
    ai_provider: str = Field(
        default="Google Gemini",
        description="Generation engine: Google Gemini or Deterministic IAQ Engine",
    )
    is_fallback: bool = Field(
        default=False,
        description="True if deterministic rule-based fallback was used for explanatory content",
    )
