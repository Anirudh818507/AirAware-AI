from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import settings
from backend.app.core.errors import AppException
from backend.app.models.air_quality import (
    AirQualityIndices,
    AirQualityResponse,
    AirQualityUnits,
    AttributionInfo,
    Coordinates,
    GridCoordinates,
    PollutantReadings,
)


def create_sample_air_data(
    latitude: float = 28.6139,
    longitude: float = 77.2090,
    pm2_5: float | None = 42.5,
    pm10: float | None = 85.0,
    us_aqi: int | None = 118,
    european_aqi: int | None = 55,
) -> AirQualityResponse:
    """Helper to produce consistent mock AirQualityResponse instances for testing."""
    return AirQualityResponse(
        coordinates=Coordinates(latitude=latitude, longitude=longitude),
        grid_coordinates=GridCoordinates(latitude=latitude, longitude=longitude, elevation=215.0),
        timestamp="2026-11-24T16:30",
        timezone="Asia/Kolkata",
        timezone_abbreviation="GMT+5:30",
        utc_offset_seconds=19800,
        pollutants=PollutantReadings(
            pm2_5=pm2_5,
            pm10=pm10,
            carbon_monoxide=650.0,
            nitrogen_dioxide=28.4,
            sulphur_dioxide=12.1,
            ozone=48.2,
        ),
        indices=AirQualityIndices(
            european_aqi=european_aqi,
            us_aqi=us_aqi,
        ),
        units=AirQualityUnits(),
        attribution=AttributionInfo(),
    )


def test_ai_assistant_successful_gemini_response(client: TestClient) -> None:
    """Verify that a successful Gemini generation returns HTTP 200, is_fallback=False, and expected answer."""
    sample_air_data = create_sample_air_data()
    expected_answer = (
        "Air quality in your area is currently Moderate with PM2.5 at 42.5 μg/m³. "
        "Sensitive individuals should reduce prolonged outdoor exertion."
    )

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = expected_answer
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-test-key-123"), patch(
        "backend.app.services.ai_assistant_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "question": "Can I go for a jog in the park today?",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "user_type": "runner",
            "activity": "jogging",
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is False
    assert data["ai_provider"] == "Google Gemini"
    assert data["answer"] == expected_answer
    assert data["timestamp"] == "2026-11-24T16:30"


def test_ai_assistant_missing_api_key(client: TestClient) -> None:
    """Verify that when GEMINI_API_KEY is not configured, a graceful fallback response is returned."""
    sample_air_data = create_sample_air_data(pm2_5=42.5, pm10=85.0)

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "question": "Should I wear an N95 mask outside today?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Fallback"
    assert "temporarily unable to generate a personalized AI response" in data["answer"]
    assert "42.5 μg/m³" in data["answer"]
    assert "85.0 μg/m³" in data["answer"]
    assert data["timestamp"] == "2026-11-24T16:30"


def test_ai_assistant_gemini_api_exception(client: TestClient) -> None:
    """Verify that unexpected Gemini API exceptions trigger the fallback response rather than crashing."""
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("ResourceExhausted: Quota exceeded")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-test-key-123"), patch(
        "backend.app.services.ai_assistant_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "question": "Is it safe for children to play outside?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Fallback"
    assert "temporarily unable" in data["answer"]


def test_ai_assistant_gemini_timeout_triggers_fallback(client: TestClient) -> None:
    """Verify that a timeout during Gemini generation triggers the deterministic fallback."""
    import asyncio
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = asyncio.TimeoutError("Gemini call timed out")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-test-key-123"), patch(
        "backend.app.services.ai_assistant_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "question": "Is it safe for children to play outside during smog?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Fallback"
    assert "temporarily unable" in data["answer"]


def test_ai_assistant_empty_gemini_response(client: TestClient) -> None:
    """Verify that an empty response string from Gemini triggers the fallback response."""
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = ""  # Empty text returned
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-test-key-123"), patch(
        "backend.app.services.ai_assistant_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "question": "What precautions should asthma patients take?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Fallback"


@pytest.mark.parametrize(
    "lat,lon",
    [
        (95.0, 77.2090),    # Latitude > 90
        (-95.0, 77.2090),   # Latitude < -90
        (28.6139, 185.0),   # Longitude > 180
        (28.6139, -185.0),  # Longitude < -180
    ],
)
def test_ai_assistant_invalid_request_coordinates(
    client: TestClient, lat: float, lon: float
) -> None:
    """Verify that out-of-bounds coordinates return HTTP 422 with standardized validation error."""
    payload = {
        "question": "What is the air quality outlook for today?",
        "latitude": lat,
        "longitude": lon,
    }
    response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "Request validation failed" in data["error"]["message"]


@pytest.mark.parametrize("invalid_q", ["", "a", "hi"])
def test_ai_assistant_invalid_question_length(
    client: TestClient, invalid_q: str
) -> None:
    """Verify that questions shorter than 3 characters return HTTP 422 with validation error."""
    payload = {
        "question": invalid_q,
        "latitude": 28.6139,
        "longitude": 77.2090,
    }
    response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_ai_assistant_null_pollutant_readings(client: TestClient) -> None:
    """Verify that when pollutant readings are null, fallback answers format gracefully without 'None μg/m³'."""
    sample_air_data = create_sample_air_data(pm2_5=None, pm10=None)

    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "question": "Can I open the windows today?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    # Verify that "None μg/m³" is NOT in the answer
    assert "None μg/m³" not in data["answer"]
    assert "currently unavailable" in data["answer"]


def test_ai_assistant_upstream_open_meteo_failure(client: TestClient) -> None:
    """Verify that when the underlying Open-Meteo air quality service fails, standard HTTP error is returned."""
    with patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        side_effect=AppException(
            message="Upstream air quality service timed out. Please try again later.",
            status_code=504,
            error_code="UPSTREAM_TIMEOUT",
        ),
    ):
        payload = {
            "question": "Should I go for cycling?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 504
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_TIMEOUT"
    assert "timed out" in data["error"]["message"]


def test_ai_assistant_server_error_logging(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    """Verify that ServerError logs HTTP status code and diagnostic message without leaking credentials."""
    import logging
    from google.genai.errors import ServerError

    sample_air_data = create_sample_air_data()
    server_err = ServerError(
        503,
        {
            "error": {
                "code": 503,
                "message": "The model is overloaded. Please try again later.",
                "status": "UNAVAILABLE",
            }
        },
    )

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = server_err
    mock_client.aio.__aenter__.return_value = mock_async_client

    with caplog.at_level(logging.WARNING), patch(
        "backend.app.services.ai_assistant_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-test-key-123"), patch(
        "backend.app.services.ai_assistant_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "question": "Can I jog outside right now?",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        response = client.post("/api/v1/ai-assistant/ask", json=payload)

    assert response.status_code == 200
    assert response.json()["is_fallback"] is True
    log_text = caplog.text
    assert "ServerError" in log_text
    assert "[Code: 503]" in log_text
    assert "[Status: UNAVAILABLE]" in log_text
    assert "The model is overloaded. Please try again later." in log_text

