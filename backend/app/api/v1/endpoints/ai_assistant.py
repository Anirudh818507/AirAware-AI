from fastapi import APIRouter, status

from backend.app.models.ai_assistant import (
    AIAssistantRequest,
    AIAssistantResponse,
)
from backend.app.services.ai_assistant_service import (
    ai_assistant_service,
)

router = APIRouter(tags=["AI Assistant"])


@router.post(
    "/ai-assistant/ask",
    response_model=AIAssistantResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask AirAware AI",
    description=(
        "Answers user questions using current air-quality data "
        "and Google Gemini."
    ),
)
async def ask_air_quality_question(
    request: AIAssistantRequest,
) -> AIAssistantResponse:

    return await ai_assistant_service.ask_question(request)