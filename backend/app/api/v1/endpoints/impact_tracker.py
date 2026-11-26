from typing import List, Optional

from fastapi import APIRouter, Depends, Header, status

from backend.app.models.impact_tracker import (
    CumulativeImpactResponse,
    FactorCatalogResponse,
    ResetResponse,
    RevokeResponse,
    TrackerSessionResponse,
    TripDeleteResponse,
    TripLogRequest,
    TripLogResponse,
)
from backend.app.services.impact_tracker_service import impact_tracker_service

router = APIRouter(prefix="/impact", tags=["Personal Environmental Impact Tracker"])


def get_current_token_hash(
    x_tracker_token: Optional[str] = Header(
        None,
        alias="X-Tracker-Token",
        description="Anonymous bearer token returned by POST /api/v1/impact/session",
    ),
) -> str:
    """
    FastAPI dependency validating the tracker token header.
    Returns the SHA-256 token hash if active, or raises 401 Unauthorized.
    """
    return impact_tracker_service.validate_token(x_tracker_token)


@router.get(
    "/factors",
    response_model=FactorCatalogResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Transport Emission Factors Catalog",
    description=(
        "Returns the complete catalog of operational transport emission factors (g CO2/pkm), "
        "including occupancy assumptions and transparency provenance ratings."
    ),
)
async def get_factors_catalog() -> FactorCatalogResponse:
    """
    Retrieve all operational emission factors and metadata without requiring authentication.
    """
    return impact_tracker_service.get_factor_catalog()


@router.post(
    "/session",
    response_model=TrackerSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Initialize Anonymous Tracker Session",
    description=(
        "Generates a cryptographically random anonymous token for private, client-held tracking. "
        "The token hash is persisted in the backend database."
    ),
)
async def create_tracker_session() -> TrackerSessionResponse:
    """
    Create a new anonymous tracker session and return its bearer token.
    """
    return impact_tracker_service.create_session()


@router.post(
    "/log",
    response_model=TripLogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log Sustainable Trip",
    description=(
        "Records a completed trip, calculates baseline and chosen emissions, and records avoided CO2 "
        "under the authenticated tracker session."
    ),
)
async def log_trip(
    request: TripLogRequest,
    token_hash: str = Depends(get_current_token_hash),
) -> TripLogResponse:
    """
    Log a trip against the current session.
    """
    return impact_tracker_service.log_trip(token_hash, request)


@router.get(
    "/summary",
    response_model=CumulativeImpactResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Cumulative Impact Summary",
    description=(
        "Aggregates total logged distance, estimated avoided CO2 emissions, practical equivalencies, "
        "and mode breakdown for the authenticated session."
    ),
)
async def get_cumulative_summary(
    token_hash: str = Depends(get_current_token_hash),
) -> CumulativeImpactResponse:
    """
    Retrieve cumulative environmental impact for the authenticated session.
    """
    return impact_tracker_service.get_cumulative_impact(token_hash)


@router.get(
    "/trips",
    response_model=List[TripLogResponse],
    status_code=status.HTTP_200_OK,
    summary="List Logged Trips",
    description="Lists all logged trips belonging to the authenticated tracker session.",
)
async def list_trips(
    token_hash: str = Depends(get_current_token_hash),
) -> List[TripLogResponse]:
    """
    Get full list of logged trips for the authenticated session.
    """
    return impact_tracker_service.get_trips(token_hash)


@router.delete(
    "/trips/{trip_id}",
    response_model=TripDeleteResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete Single Trip Record",
    description=(
        "Deletes a specific trip record. Requires the trip to belong to the authenticated session."
    ),
)
async def delete_trip(
    trip_id: int,
    token_hash: str = Depends(get_current_token_hash),
) -> TripDeleteResponse:
    """
    Delete a single trip record by ID.
    """
    return impact_tracker_service.delete_trip(token_hash, trip_id)


@router.delete(
    "/reset",
    response_model=ResetResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset Trip History",
    description=(
        "Clears all logged trip records for the authenticated session while keeping the token active."
    ),
)
async def reset_history(
    token_hash: str = Depends(get_current_token_hash),
) -> ResetResponse:
    """
    Delete all trip records associated with the token.
    """
    return impact_tracker_service.reset_history(token_hash)


@router.post(
    "/revoke",
    response_model=RevokeResponse,
    status_code=status.HTTP_200_OK,
    summary="Revoke Token and Delete Records",
    description=(
        "Permanently revokes the session token and purges all associated trip records. "
        "Any future requests using this token will be rejected with 401 Unauthorized."
    ),
)
async def revoke_session(
    token_hash: str = Depends(get_current_token_hash),
) -> RevokeResponse:
    """
    Revoke token and permanently delete all records.
    """
    return impact_tracker_service.revoke_session(token_hash)
