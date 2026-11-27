import asyncio
import logging
from typing import Any, Optional

from google import genai

from backend.app.core.config import settings
from backend.app.models.ai_assistant import (
    AIAssistantRequest,
    AIAssistantResponse,
)
from backend.app.services.air_quality_service import air_quality_service

logger = logging.getLogger(__name__)


class AIAssistantService:
    """Service orchestrating AI personal environmental recommendations using Gemini and live telemetry."""

    def __init__(self, client: Optional[Any] = None) -> None:
        """
        Initialize service with an optional pre-configured Gemini client.
        Useful for dependency injection and automated testing.
        """
        self._client = client

    async def ask_question(
        self, request: AIAssistantRequest
    ) -> AIAssistantResponse:

        # Step 1: Fetch live air-quality data
        air_data = await air_quality_service.get_current_air_quality(
            latitude=request.latitude,
            longitude=request.longitude,
        )

        pollutants = air_data.pollutants
        indices = air_data.indices

        # Step 2: Prepare environmental context for Gemini
        air_context = f"""
        Current Air Quality Information:

        Location coordinates:
        Latitude: {request.latitude}
        Longitude: {request.longitude}

        Data timestamp: {air_data.timestamp}

        Pollutant readings:
        PM2.5: {pollutants.pm2_5 if pollutants.pm2_5 is not None else 'unavailable'} μg/m³
        PM10: {pollutants.pm10 if pollutants.pm10 is not None else 'unavailable'} μg/m³
        Carbon Monoxide: {pollutants.carbon_monoxide if pollutants.carbon_monoxide is not None else 'unavailable'} μg/m³
        Nitrogen Dioxide: {pollutants.nitrogen_dioxide if pollutants.nitrogen_dioxide is not None else 'unavailable'} μg/m³
        Sulphur Dioxide: {pollutants.sulphur_dioxide if pollutants.sulphur_dioxide is not None else 'unavailable'} μg/m³
        Ozone: {pollutants.ozone if pollutants.ozone is not None else 'unavailable'} μg/m³

        European AQI: {indices.european_aqi if indices.european_aqi is not None else 'unavailable'}
        US AQI: {indices.us_aqi if indices.us_aqi is not None else 'unavailable'}
        """

        # Step 3: Prepare the user's personal context
        user_context = f"""
        User category: {request.user_type or "Not specified"}
        Planned activity: {request.activity or "Not specified"}
        User question: {request.question}
        """

        # Step 4: Build instructions for Gemini
        prompt = f"""
        You are AirAware AI, a helpful urban air-quality assistant.

        Use the supplied air-quality readings to answer the user's question.

        Guidelines:
        1. Give simple, practical and personalized advice.
        2. Explain which pollutants are relevant to the situation.
        3. Suggest safer alternatives when outdoor exposure may be a concern.
        4. Never invent air-quality readings.
        5. Do not claim that European AQI or US AQI is India's CPCB AQI.
        6. Clearly mention when data is estimated by atmospheric models.
        7. Do not describe a single instantaneous reading as proof of
           compliance with long-term health guidelines.
        8. If readings are missing, clearly say so.
        9. Keep the answer easy to understand.

        {air_context}

        {user_context}

        Provide a useful answer to the user's question.
        """

        # Step 5: Generate the answer using Gemini
        try:
            client = self._client
            if client is None:
                if not settings.GEMINI_API_KEY:
                    raise ValueError("Gemini API key is not configured.")

                client = genai.Client(
                    api_key=settings.GEMINI_API_KEY
                )

            async with client.aio as async_client:
                response = await asyncio.wait_for(
                    async_client.models.generate_content(
                        model=settings.GEMINI_MODEL,
                        contents=prompt,
                    ),
                    timeout=settings.GEMINI_TIMEOUT_SECONDS,
                )

            answer = response.text

            if not answer:
                raise ValueError("Gemini returned an empty response.")

            return AIAssistantResponse(
                answer=answer,
                timestamp=air_data.timestamp,
                ai_provider="Google Gemini",
                is_fallback=False,
            )

        except Exception as exc:
            # Step 6: Safely extract diagnostics without logging keys or credentials
            exc_class = exc.__class__.__name__
            status_code = getattr(exc, "code", None)
            google_status = getattr(exc, "status", None)
            raw_message = getattr(exc, "message", None)

            # If no exc.message attribute, capture safe standard message
            if not raw_message and isinstance(exc, (ValueError, RuntimeError)):
                raw_message = str(exc)

            # Sanitize and limit the diagnostic message
            safe_message = None
            if raw_message and isinstance(raw_message, str):
                msg_lower = raw_message.lower()
                # Ensure no sensitive authorization tokens or keys are present
                if not any(token in msg_lower for token in ("key=", "bearer ", "token", "auth", "secret")):
                    safe_message = raw_message.strip()[:200]

            log_parts = [exc_class]
            if status_code is not None:
                log_parts.append(f"[Code: {status_code}]")
            if google_status is not None:
                log_parts.append(f"[Status: {google_status}]")
            if safe_message:
                log_parts.append(f"- {safe_message}")

            logger.warning(
                "Gemini AI generation failed, utilizing fallback response: %s",
                " ".join(log_parts),
            )

            # Format pollutant values gracefully, avoiding "None μg/m³"
            pm2_5_display = (
                f"{pollutants.pm2_5} μg/m³"
                if pollutants.pm2_5 is not None
                else "currently unavailable"
            )
            pm10_display = (
                f"{pollutants.pm10} μg/m³"
                if pollutants.pm10 is not None
                else "currently unavailable"
            )

            fallback_answer = (
                "I'm temporarily unable to generate a personalized AI "
                "response. Please try again shortly. "
                "The latest available pollutant readings are model "
                "estimates, not direct ground-station measurements. "
                f"Your PM2.5 reading is {pm2_5_display} "
                f"and PM10 reading is {pm10_display}. "
                "Consider reducing strenuous outdoor activity if "
                "pollution levels are elevated."
            )

            return AIAssistantResponse(
                answer=fallback_answer,
                timestamp=air_data.timestamp,
                ai_provider="Fallback",
                is_fallback=True,
            )


ai_assistant_service = AIAssistantService()
