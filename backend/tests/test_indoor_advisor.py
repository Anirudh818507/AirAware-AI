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
    pm2_5: float | None = 22.0,
    pm10: float | None = 45.0,
    us_aqi: int | None = 72,
    european_aqi: int | None = 35,
    ozone: float | None = 30.0,
    nitrogen_dioxide: float | None = 20.0,
) -> AirQualityResponse:
    """Helper to produce consistent mock AirQualityResponse instances for indoor advisor tests."""
    return AirQualityResponse(
        coordinates=Coordinates(latitude=latitude, longitude=longitude),
        grid_coordinates=GridCoordinates(latitude=latitude, longitude=longitude, elevation=215.0),
        timestamp="2026-11-25T10:00",
        timezone="Asia/Kolkata",
        timezone_abbreviation="GMT+5:30",
        utc_offset_seconds=19800,
        pollutants=PollutantReadings(
            pm2_5=pm2_5,
            pm10=pm10,
            carbon_monoxide=400.0,
            nitrogen_dioxide=nitrogen_dioxide,
            sulphur_dioxide=8.0,
            ozone=ozone,
        ),
        indices=AirQualityIndices(
            european_aqi=european_aqi,
            us_aqi=us_aqi,
        ),
        units=AirQualityUnits(),
        attribution=AttributionInfo(),
    )


def test_indoor_advisor_gemini_success(client: TestClient) -> None:
    """Verify that valid Gemini generation fuses with deterministic safety fields with HTTP 200."""
    sample_air_data = create_sample_air_data(pm2_5=12.0, us_aqi=45)
    mock_gemini_json = {
        "summary": "Outdoor air is clean and fresh. Indoor air quality can be easily maintained with fresh air exchange.",
        "ventilation_recommendation": "Open windows to allow cross-ventilation.",
        "ventilation_priority_action": "Open opposing windows for 20-30 minutes to flush indoor air.",
        "purifier_guidance": "Air purifier operation is optional given clean ambient conditions.",
        "source_mitigation_controls": [
            "Maintain clean cooking surfaces.",
            "Use microfiber dusting rather than dry sweeping.",
        ],
        "general_tips": [
            "Maintain indoor relative humidity between 30% and 50%.",
            "Periodically check window seals.",
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = f"```json\n{json.dumps(mock_gemini_json)}\n```"
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.indoor_advisor_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "living_room",
            "ventilation_type": "natural_windows",
            "has_air_purifier": False,
            "active_indoor_sources": [],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Google Gemini"
    assert data["is_fallback"] is False
    assert data["estimated_indoor_risk"] == "low"
    assert data["ventilation"]["window_policy"] == "open_for_fresh_air_optional"
    assert data["purifier"]["recommended_mode"] == "optional"
    assert data["outdoor_context"]["aqi_scale"] == "US EPA AQI"
    assert data["outdoor_context"]["pm2_5"] == 12.0
    assert len(data["source_mitigation"]["priority_controls"]) >= 1
    assert len(data["general_tips"]) >= 1


def test_indoor_advisor_deterministic_fields_override(client: TestClient) -> None:
    """
    Verify that even if Gemini outputs different risk or window recommendations,
    the deterministic engine is the SOLE authority for estimated_indoor_risk,
    ventilation.window_policy, and purifier.recommended_mode.
    """
    # Outdoor PM2.5 = 65.0 (Unhealthy / severe)
    sample_air_data = create_sample_air_data(pm2_5=65.0, us_aqi=156)
    mock_gemini_json = {
        "summary": "Outdoor air is polluted, but Gemini will attempt to suggest opening windows.",
        "ventilation_recommendation": "Try opening a window for a quick breeze.",
        "ventilation_priority_action": "Open windows slightly.",
        "purifier_guidance": "Turn off the purifier to save power.",
        "source_mitigation_controls": ["Avoid smoking."],
        "general_tips": ["Rest well."],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_gemini_json)
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.indoor_advisor_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "bedroom",
            "has_air_purifier": True,
            "active_indoor_sources": [],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    # Risk and policy are strictly enforced by deterministic safety rules
    assert data["estimated_indoor_risk"] in ("high", "critical")
    assert data["ventilation"]["window_policy"] == "keep_closed"
    assert data["purifier"]["recommended_mode"] == "run_high"


def test_indoor_advisor_fallback_on_gemini_error(client: TestClient) -> None:
    """Verify deterministic fallback when Gemini raises an exception."""
    sample_air_data = create_sample_air_data(pm2_5=40.0, us_aqi=112)

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("Gemini service unavailable")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.indoor_advisor_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "kitchen",
            "active_indoor_sources": ["cooking"],
            "has_air_purifier": False,
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Deterministic IAQ Engine"
    assert data["is_fallback"] is True
    assert data["estimated_indoor_risk"] in ("high", "critical")
    assert data["ventilation"]["window_policy"] == "keep_closed"
    assert data["purifier"]["recommended_mode"] == "strongly_recommended_to_acquire"
    assert len(data["source_mitigation"]["priority_controls"]) >= 1


def test_indoor_advisor_fallback_on_invalid_json(client: TestClient) -> None:
    """Verify deterministic fallback when Gemini returns malformed non-JSON output."""
    sample_air_data = create_sample_air_data(pm2_5=10.0, us_aqi=40)

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = "This is plain conversational text without JSON brackets."
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.indoor_advisor_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "living_room",
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Deterministic IAQ Engine"
    assert data["is_fallback"] is True
    assert data["estimated_indoor_risk"] == "low"


def test_indoor_advisor_fallback_when_api_key_missing(client: TestClient) -> None:
    """Verify immediate deterministic fallback when GEMINI_API_KEY is not set."""
    sample_air_data = create_sample_air_data(pm2_5=18.0, us_aqi=63)

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "living_room",
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Deterministic IAQ Engine"
    assert data["is_fallback"] is True


def test_indoor_advisor_high_outdoor_pollution_keeps_windows_closed(client: TestClient) -> None:
    """Verify that when outdoor PM2.5 > 35.4 μg/m³, window_policy is authoritatively keep_closed."""
    sample_air_data = create_sample_air_data(pm2_5=85.0, us_aqi=166)

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "has_air_purifier": True,
            "active_indoor_sources": ["cooking"],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ventilation"]["window_policy"] == "keep_closed"
    assert data["purifier"]["recommended_mode"] == "run_high"


def test_indoor_advisor_exhaust_cautious_under_severe_pollution(client: TestClient) -> None:
    """
    Verify that under severe outdoor pollution with active indoor cooking sources,
    exhaust ventilation advice cautions about negative pressure drawing outdoor air indoors,
    and prioritizes stopping the source directly.
    """
    sample_air_data = create_sample_air_data(pm2_5=75.0, us_aqi=161)

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "kitchen",
            "active_indoor_sources": ["frying", "cooking"],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ventilation"]["window_policy"] == "keep_closed"
    # Action must caution about negative pressure / replacement outdoor air infiltration
    action_text = data["ventilation"]["priority_action"].lower()
    assert "negative pressure" in action_text or "replacement air" in action_text or "cracks" in action_text
    # Source mitigation must emphasize stopping/reducing the source directly
    assert any("cook" in ctrl.lower() or "lid" in ctrl.lower() for ctrl in data["source_mitigation"]["priority_controls"])


def test_indoor_advisor_clean_outdoor_with_sources(client: TestClient) -> None:
    """Verify that when outdoor air is clean and indoor sources exist, natural dilution is recommended."""
    sample_air_data = create_sample_air_data(pm2_5=8.0, us_aqi=33)

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "room_type": "kitchen",
            "ventilation_type": "natural_windows",
            "active_indoor_sources": ["cooking"],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ventilation"]["window_policy"] == "open_for_fresh_air_optional"
    assert "open" in data["ventilation"]["priority_action"].lower()


def test_indoor_advisor_purifier_presence_and_modes(client: TestClient) -> None:
    """Verify purifier mode switches properly between presence and absence."""
    # Good outdoor air
    sample_air_data = create_sample_air_data(pm2_5=10.0, us_aqi=41)

    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        # Case A: Purifier present in clean air -> run_low_optional
        res_a = client.post(
            "/api/v1/indoor-advisor/advise",
            json={"latitude": 28.6139, "longitude": 77.2090, "has_air_purifier": True},
        )
        assert res_a.status_code == 200
        assert res_a.json()["purifier"]["recommended_mode"] == "run_low_optional"

        # Case B: Purifier absent in clean air -> optional
        res_b = client.post(
            "/api/v1/indoor-advisor/advise",
            json={"latitude": 28.6139, "longitude": 77.2090, "has_air_purifier": False},
        )
        assert res_b.status_code == 200
        assert res_b.json()["purifier"]["recommended_mode"] == "optional"


def test_indoor_advisor_privacy_vulnerable_occupants_not_logged(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    """Verify vulnerable occupants data is never logged even during exceptions."""
    sample_air_data = create_sample_air_data()

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("Simulated API failure")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with caplog.at_level(logging.WARNING), patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.indoor_advisor_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "vulnerable_occupants": ["infant_twin_boys", "severe_childhood_asthma"],
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 200
    log_text = caplog.text.lower()
    assert "infant_twin_boys" not in log_text
    assert "severe_childhood_asthma" not in log_text
    assert "mock-key" not in log_text


def test_indoor_advisor_coordinate_validation(client: TestClient) -> None:
    """Verify invalid geographic coordinates trigger HTTP 422 Unprocessable Entity."""
    # Bad latitude > 90
    res_lat = client.post(
        "/api/v1/indoor-advisor/advise",
        json={"latitude": 95.0, "longitude": 77.2090},
    )
    assert res_lat.status_code == 422

    # Bad longitude > 180
    res_lon = client.post(
        "/api/v1/indoor-advisor/advise",
        json={"latitude": 28.6139, "longitude": 185.0},
    )
    assert res_lon.status_code == 422


def test_indoor_advisor_upstream_failure(client: TestClient) -> None:
    """Verify upstream Open-Meteo failure propagates appropriately."""
    with patch(
        "backend.app.services.indoor_advisor_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        side_effect=AppException(
            status_code=504,
            message="Upstream air quality service timed out",
            error_code="UPSTREAM_TIMEOUT",
        ),
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        res = client.post("/api/v1/indoor-advisor/advise", json=payload)

    assert res.status_code == 504
    data = res.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_TIMEOUT"
