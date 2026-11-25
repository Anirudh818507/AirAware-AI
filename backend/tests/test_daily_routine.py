import json
import logging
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
    """Helper to produce consistent mock AirQualityResponse instances for routine tests."""
    return AirQualityResponse(
        coordinates=Coordinates(latitude=latitude, longitude=longitude),
        grid_coordinates=GridCoordinates(latitude=latitude, longitude=longitude, elevation=215.0),
        timestamp="2026-11-25T07:30",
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


def test_generate_routine_gemini_success(client: TestClient) -> None:
    """Verify that valid Gemini output produces HTTP 200, is_fallback=False, and validated schema."""
    sample_air_data = create_sample_air_data()
    mock_gemini_json = {
        "summary": "Current atmospheric conditions show moderate particulate concentration.",
        "routine_schedule": [
            {
                "activity": "Morning Jog",
                "time_of_day": "Morning (7:00 AM – 9:00 AM)",
                "suitability": "moderate",
                "recommendation": "Jog at reduced intensity; avoid busy traffic intersections.",
                "indoor_alternative": "Indoor treadmill session or stationary cycling.",
            },
            {
                "activity": "Evening Walk",
                "time_of_day": "Evening (6:00 PM – 7:30 PM)",
                "suitability": "safe",
                "recommendation": "Fine for a light stroll after rush hour traffic clears.",
                "indoor_alternative": None,
            },
        ],
        "general_precautions": [
            "Monitor current local air quality before extended outdoor exercise.",
            "Stay hydrated and avoid high-traffic corridors.",
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = f"```json\n{json.dumps(mock_gemini_json)}\n```"
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key-123"), patch(
        "backend.app.services.daily_routine_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "user_type": "runner",
            "planned_activities": ["Morning Jog", "Evening Walk"],
            "health_sensitivities": "mild dust sensitivity",
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is False
    assert data["ai_provider"] == "Google Gemini"
    assert data["air_quality_baseline"]["aqi_scale"] == "US EPA AQI"
    assert data["air_quality_baseline"]["pm2_5"] == 42.5
    assert len(data["routine_schedule"]) == 2
    assert data["routine_schedule"][0]["activity"] == "Morning Jog"
    assert data["routine_schedule"][0]["suitability"] == "moderate"
    assert "treadmill" in data["routine_schedule"][0]["indoor_alternative"].lower()
    # Verify mandatory disclaimers
    assert "NOT confirmed future hourly forecasts" in data["disclaimer"]
    assert "NOT be interpreted as Indian Central Pollution Control Board (CPCB) National AQI" in data["disclaimer"]


def test_generate_routine_gemini_invalid_json_triggers_deterministic_fallback(
    client: TestClient,
) -> None:
    """Verify that unparseable Gemini responses trigger the deterministic fallback without 500 error."""
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    # Malformed / plain text output that fails JSON parsing
    mock_response.text = "I am an AI and here is my advice: don't go outside today."
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key-123"), patch(
        "backend.app.services.daily_routine_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "planned_activities": ["Morning Run", "Outdoor Gardening"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Deterministic Routine Engine"
    assert len(data["routine_schedule"]) == 2
    assert data["routine_schedule"][0]["activity"] == "Morning Run"


def test_generate_routine_missing_api_key(client: TestClient) -> None:
    """Verify that missing GEMINI_API_KEY cleanly invokes the deterministic fallback."""
    sample_air_data = create_sample_air_data(pm2_5=12.0, us_aqi=45)

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 13.0827,
            "longitude": 80.2707,
            "planned_activities": ["Walk in the park", "Office Commute"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Deterministic Routine Engine"
    assert data["air_quality_baseline"]["aqi_scale"] == "US EPA AQI"
    assert len(data["routine_schedule"]) == 2


def test_generate_routine_gemini_exception(client: TestClient) -> None:
    """Verify that Gemini API network/quota exceptions trigger deterministic fallback."""
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("ResourceExhausted: 429 quota")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key-123"), patch(
        "backend.app.services.daily_routine_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "planned_activities": ["Evening Jog"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    assert data["ai_provider"] == "Deterministic Routine Engine"


def test_generate_routine_indoor_alternatives_under_high_pollution(client: TestClient) -> None:
    """Verify that under elevated pollution (PM2.5 > 55 μg/m³), strenuous activities require indoor alternatives."""
    high_pollution_data = create_sample_air_data(pm2_5=120.0, us_aqi=184)

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=high_pollution_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "user_type": "athlete",
            "planned_activities": ["Morning Run", "Outdoor Football Match"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["is_fallback"] is True
    schedule = data["routine_schedule"]

    # Both high-exertion outdoor activities should be avoided outdoors
    for item in schedule:
        assert item["suitability"] == "avoid_outdoor"
        assert item["indoor_alternative"] is not None
        assert len(item["indoor_alternative"]) > 10


def test_generate_routine_good_air_quality(client: TestClient) -> None:
    """Verify that under good air quality (PM2.5 <= 15 μg/m³), outdoor activities are rated safe."""
    clean_air_data = create_sample_air_data(pm2_5=9.0, us_aqi=32)

    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=clean_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 13.0827,
            "longitude": 80.2707,
            "planned_activities": ["Morning Cycling", "Park Picnic"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    data = response.json()
    for item in data["routine_schedule"]:
        assert item["suitability"] == "safe"
        assert item["indoor_alternative"] is None


@pytest.mark.parametrize(
    "lat,lon",
    [
        (95.0, 77.2090),
        (-95.0, 77.2090),
        (28.6139, 185.0),
        (28.6139, -185.0),
    ],
)
def test_generate_routine_invalid_coordinates(
    client: TestClient, lat: float, lon: float
) -> None:
    """Verify that out-of-range coordinates return HTTP 422 with validation error."""
    payload = {
        "latitude": lat,
        "longitude": lon,
        "planned_activities": ["Daily walk"],
    }
    response = client.post("/api/v1/routine/generate", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_generate_routine_empty_activities(client: TestClient) -> None:
    """Verify that empty activity list returns HTTP 422."""
    payload = {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "planned_activities": [],
    }
    response = client.post("/api/v1/routine/generate", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_generate_routine_too_many_activities(client: TestClient) -> None:
    """Verify that more than 10 activities return HTTP 422."""
    payload = {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "planned_activities": [f"Activity {i}" for i in range(11)],
    }
    response = client.post("/api/v1/routine/generate", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_generate_routine_privacy_not_logged(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    """Verify that confidential health sensitivity information is never emitted in application logs."""
    sample_air_data = create_sample_air_data()
    secret_condition = "chronic obstructive pulmonary disease and severe dust allergy"

    with caplog.at_level(logging.WARNING), patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "planned_activities": ["Walking"],
            "health_sensitivities": secret_condition,
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 200
    # Crucial privacy assertion: secret medical text must NEVER appear in logger records
    assert secret_condition not in caplog.text


def test_generate_routine_upstream_open_meteo_failure(client: TestClient) -> None:
    """Verify that upstream weather/air quality failure propagates standardized HTTP 504/502 error."""
    with patch(
        "backend.app.services.daily_routine_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        side_effect=AppException(
            message="Upstream air quality service timed out.",
            status_code=504,
            error_code="UPSTREAM_TIMEOUT",
        ),
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "planned_activities": ["Cycling"],
        }
        response = client.post("/api/v1/routine/generate", json=payload)

    assert response.status_code == 504
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_TIMEOUT"
