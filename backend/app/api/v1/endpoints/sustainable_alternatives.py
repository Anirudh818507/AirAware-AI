from fastapi import APIRouter, status

from backend.app.models.sustainable_alternatives import (
    SustainableAlternativesRequest,
    SustainableAlternativesResponse,
)
from backend.app.services.sustainable_alternatives_service import (
    sustainable_alternatives_service,
)

router = APIRouter(tags=["Sustainable Alternatives"])


@router.post(
    "/sustainable-alternatives/recommend",
    response_model=SustainableAlternativesResponse,
    status_code=status.HTTP_200_OK,
    summary="Recommend Sustainable Activity and Travel Alternatives",
    description=(
        "Evaluates practical, lower-emission travel and activity alternatives constrained by "
        "live outdoor US EPA AQI exposure safety and user context. Provides qualitative environmental "
        "benefits and realistic trade-offs."
    ),
)
async def recommend_sustainable_alternatives(
    request: SustainableAlternativesRequest,
) -> SustainableAlternativesResponse:
    """
    Generate actionable sustainable alternatives and travel exposure guidance.
    """
    return await sustainable_alternatives_service.get_recommendations(request)
