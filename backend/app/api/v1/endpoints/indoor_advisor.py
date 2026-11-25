from fastapi import APIRouter, status

from backend.app.models.indoor_advisor import (
    IndoorAdvisorRequest,
    IndoorAdvisorResponse,
)
from backend.app.services.indoor_advisor_service import (
    indoor_advisor_service,
)

router = APIRouter(tags=["Indoor Advisor"])


@router.post(
    "/indoor-advisor/advise",
    response_model=IndoorAdvisorResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Indoor Air Quality and Ventilation Advice",
    description=(
        "Evaluates qualitative indoor air quality risk based on live outdoor atmospheric telemetry "
        "and user-reported room conditions. Provides authoritative deterministic safety recommendations "
        "for window ventilation, air purification, and indoor source mitigation."
    ),
)
async def get_indoor_advice(
    request: IndoorAdvisorRequest,
) -> IndoorAdvisorResponse:
    """
    Generate actionable indoor air quality advice and ventilation safety directives.
    """
    return await indoor_advisor_service.get_advice(request)
