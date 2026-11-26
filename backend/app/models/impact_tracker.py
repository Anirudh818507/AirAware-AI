from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class FactorProvenance(str, Enum):
    """
    Provenance category for travel emission factors.
    Strictly categorizes whether a factor is modeled zero combustion,
    source-unverified, or an assumed working value.
    """

    MODELED_ZERO = "modeled_zero"
    SOURCE_UNVERIFIED = "source_unverified"
    ASSUMED = "assumed"


class TravelMode(str, Enum):
    """
    Supported travel modes for baseline comparison and chosen alternatives.
    All factors are normalized to grams CO2 per passenger-kilometer (g CO2/pkm).
    """

    SOLO_CAR = "solo_car"
    MOTORCYCLE_SCOOTER = "motorcycle_scooter"
    RIDE_HAILING_CAB = "ride_hailing_cab"
    WALKING = "walking"
    BICYCLE = "bicycle"
    E_BIKE = "e_bike"
    CITY_BUS = "city_bus"
    METRO_RAIL = "metro_rail"
    CARPOOL_2 = "carpool_2"
    CARPOOL_3_PLUS = "carpool_3_plus"


class FactorMetadata(BaseModel):
    """
    Metadata and provenance for a single transport mode emission factor.
    """

    mode: TravelMode
    co2_grams_per_pkm: float
    provenance: FactorProvenance
    occupancy_basis: float
    unit: str = "g CO2/passenger-km"
    description: str


class FactorCatalogResponse(BaseModel):
    """
    Full emission factor catalog with metadata and provenance transparency.
    """

    factors: Dict[str, FactorMetadata]
    disclaimer: str = (
        "All factors represent operational CO2 emission estimates per passenger-kilometer "
        "and do not reflect real-time direct tailpipe measurements."
    )


class TrackerSessionResponse(BaseModel):
    """
    Response returned when initializing an anonymous tracker session.
    """

    token: str
    created_at: str
    message: str = (
        "Store this token securely in local client storage. "
        "Pass it via the X-Tracker-Token header for subsequent requests."
    )


class TripLogRequest(BaseModel):
    """
    Payload to log a completed sustainable trip.
    """

    activity_type: str = Field(
        default="commute",
        min_length=1,
        max_length=50,
        description="Type of activity or trip purpose (e.g. commute, errand, leisure).",
    )
    baseline_mode: TravelMode = Field(
        ...,
        description="Reference mode that would have otherwise been used.",
    )
    chosen_mode: TravelMode = Field(
        ...,
        description="Actual mode used for the trip.",
    )
    distance_km: float = Field(
        ...,
        gt=0.0,
        le=1000.0,
        description="Trip distance in kilometers (> 0, <= 1000).",
    )
    notes: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Optional brief user note.",
    )


class TripLogResponse(BaseModel):
    """
    Response acknowledging a logged trip with calculated baseline and avoided emissions.
    """

    id: int
    activity_type: str
    baseline_mode: TravelMode
    chosen_mode: TravelMode
    distance_km: float
    baseline_co2_grams: float
    chosen_co2_grams: float
    emissions_change_co2_grams: float
    avoided_co2_grams: float
    avoided_co2_kg: float
    notes: Optional[str] = None
    created_at: str
    disclaimer: str = (
        "Emissions avoided and changes are estimates based on standardized emission factors "
        "and assumed occupancy, not directly measured emissions."
    )


class ModeImpactSummary(BaseModel):
    """
    Sub-total of avoided emissions and distances grouped by chosen transport mode.
    """

    chosen_mode: TravelMode
    trips_count: int
    distance_km: float
    avoided_co2_grams: float
    avoided_co2_kg: float


class ImpactEquivalencies(BaseModel):
    """
    Practical equivalencies for estimated avoided emissions.
    """

    urban_car_km_avoided: float
    calculation_basis: str = (
        "Based on avoided emissions divided by the solo car emission factor of 136.0 g CO2/pkm."
    )


class CumulativeImpactResponse(BaseModel):
    """
    Cumulative personal environmental impact summary for a session.
    """

    total_trips: int
    total_distance_km: float
    total_avoided_co2_grams: float
    total_avoided_co2_kg: float
    equivalencies: ImpactEquivalencies
    mode_breakdown: List[ModeImpactSummary]
    disclaimer: str = (
        "Emissions avoided and changes are estimates based on standardized emission factors "
        "and assumed occupancy, not directly measured emissions."
    )


class ResetResponse(BaseModel):
    """
    Response returned when resetting trip history while preserving token.
    """

    message: str = "All trip records have been successfully deleted. Token remains active."
    deleted_trips_count: int


class RevokeResponse(BaseModel):
    """
    Response returned when permanently revoking a token and clearing records.
    """

    message: str = (
        "Token has been permanently revoked and all associated trip records deleted."
    )
    revoked_at: str
    deleted_trips_count: int


class TripDeleteResponse(BaseModel):
    """
    Response returned when deleting a single trip.
    """

    message: str = "Trip record deleted successfully"
    trip_id: int
