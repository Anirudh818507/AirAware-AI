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
    ozone: float | None = 60.0,
    nitrogen_dioxide: float | None = 25.0,
    carbon_monoxide: float | None = 500.0,
    sulphur_dioxide: float | None = 15.0,
) -> AirQualityResponse:
    """Helper to produce consistent mock AirQualityResponse instances for sustainable alternatives tests."""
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
            carbon_monoxide=carbon_monoxide,
            nitrogen_dioxide=nitrogen_dioxide,
            sulphur_dioxide=sulphur_dioxide,
            ozone=ozone,
        ),
        indices=AirQualityIndices(
            european_aqi=european_aqi,
            us_aqi=us_aqi,
        ),
        units=AirQualityUnits(),
        attribution=AttributionInfo(),
    )


# ---------------------------------------------------------------------------
# 1. Gemini success: fuses explanatory text with deterministic safety fields
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_gemini_success(client: TestClient) -> None:
    """Verify Gemini-generated text fuses with deterministic exposure fields (HTTP 200, is_fallback=False)."""
    sample_air_data = create_sample_air_data(us_aqi=42, pm2_5=10.0)
    mock_gemini_json = {
        "trip_summary": "Ambient air quality is favorable for sustainable travel today.",
        "immediate_eco_action": "Walk or use an e-bike for this short commute under clean air conditions.",
        "alternatives": [
            {
                "title": "Walking",
                "category": "active_mobility",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Air quality is good; walking is clean and emission-free.",
                "environmental_benefit": "Completely eliminates vehicle tailpipe emissions.",
                "practical_tradeoffs": "Requires comfortable footwear and modest additional time.",
            },
            {
                "title": "City Metro",
                "category": "public_transit",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Metro provides a physical cabin barrier and high-occupancy efficiency.",
                "environmental_benefit": "Cuts per-passenger emissions compared to solo driving.",
                "practical_tradeoffs": "Walking to/from station required; schedule dependence.",
            },
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = f"```json\n{json.dumps(mock_gemini_json)}\n```"
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "activity_type": "commute",
            "current_mode": "solo_car",
            "distance_km": 4.0,
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Google Gemini"
    assert data["is_fallback"] is False
    # Deterministic safety fields must be authoritatively set
    assert data["overall_exposure_concern"] == "lower_exposure_concern"
    assert data["recommended_mode_category"] in ("active_green_travel", "enclosed_public_transit")
    assert data["outdoor_context"]["aqi_scale"] == "US EPA AQI"
    assert data["outdoor_context"]["is_model_estimate"] is True
    assert data["outdoor_context"]["is_data_complete"] is True
    assert len(data["alternatives"]) >= 2
    # Deterministic engine must enforce exposure_concern_level on each alternative
    for alt in data["alternatives"]:
        if alt["category"] == "active_mobility":
            assert alt["exposure_concern_level"] == "lower_exposure_concern"
        elif alt["category"] == "public_transit":
            assert alt["exposure_concern_level"] == "lower_exposure_concern"


# ---------------------------------------------------------------------------
# 2. Deterministic override: Gemini cannot reclassify exposure concern
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_deterministic_override(client: TestClient) -> None:
    """Verify that deterministic safety fields cannot be overridden even if Gemini returns different values."""
    sample_air_data = create_sample_air_data(us_aqi=142, pm2_5=55.0)
    # Gemini tries to suggest walking as safe — this must be overridden
    mock_gemini_json = {
        "trip_summary": "Gemini incorrectly suggests active travel is safe today.",
        "immediate_eco_action": "Take a walk to reduce emissions.",
        "alternatives": [
            {
                "title": "Walking",
                "category": "active_mobility",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Great day to walk!",
                "environmental_benefit": "Zero emissions.",
                "practical_tradeoffs": "None.",
            },
            {
                "title": "City Metro",
                "category": "public_transit",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Enclosed and efficient.",
                "environmental_benefit": "High occupancy lowers per-passenger footprint.",
                "practical_tradeoffs": "Schedule dependence.",
            },
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_gemini_json)
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "distance_km": 3.0,
            "current_mode": "solo_car",
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    # AQI > 100 → deterministic engine must set avoid_outdoor_exertion
    assert data["overall_exposure_concern"] == "avoid_outdoor_exertion"
    # Active mobility must be capped at avoid_outdoor_exertion by deterministic engine
    for alt in data["alternatives"]:
        if alt["category"] == "active_mobility":
            assert alt["exposure_concern_level"] == "avoid_outdoor_exertion"


# ---------------------------------------------------------------------------
# 3. Missing us_aqi → is_data_complete=False, active travel = caution_advised
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_missing_data_missing_aqi(client: TestClient) -> None:
    """When us_aqi is None, is_data_complete=False and active travel cannot receive lower_exposure_concern."""
    sample_air_data = create_sample_air_data(us_aqi=None, pm2_5=10.0)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["outdoor_context"]["is_data_complete"] is False
    assert data["overall_exposure_concern"] == "caution_advised"
    # Active mobility must never receive lower_exposure_concern under incomplete data
    for alt in data["alternatives"]:
        if alt["category"] == "active_mobility":
            assert alt["exposure_concern_level"] != "lower_exposure_concern"


# ---------------------------------------------------------------------------
# 4. Missing pm2_5 → is_data_complete=False, active travel = caution_advised
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_missing_data_missing_pm25(client: TestClient) -> None:
    """When pm2_5 is None (even with valid us_aqi), is_data_complete=False and caution_advised is enforced."""
    sample_air_data = create_sample_air_data(us_aqi=40, pm2_5=None)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["outdoor_context"]["is_data_complete"] is False
    assert data["overall_exposure_concern"] == "caution_advised"


# ---------------------------------------------------------------------------
# 5. Both us_aqi and pm2_5 missing → incomplete, caution_advised
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_missing_data_both_missing(client: TestClient) -> None:
    """When both us_aqi and pm2_5 are None, is_data_complete=False and overall concern is caution_advised."""
    sample_air_data = create_sample_air_data(us_aqi=None, pm2_5=None)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["outdoor_context"]["is_data_complete"] is False
    assert data["overall_exposure_concern"] == "caution_advised"
    # Must never produce lower_exposure_concern for any active travel
    for alt in data["alternatives"]:
        if alt["category"] in ("active_mobility", "micro_mobility_electric"):
            assert alt["exposure_concern_level"] != "lower_exposure_concern"


# ---------------------------------------------------------------------------
# 6. Good AQI (≤ 50) → lower_exposure_concern for active travel
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_us_aqi_good_promotes_lower_exposure_concern(client: TestClient) -> None:
    """When us_aqi <= 50, active outdoor travel is assigned lower_exposure_concern."""
    sample_air_data = create_sample_air_data(us_aqi=35, pm2_5=8.0)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "distance_km": 2.5,
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["overall_exposure_concern"] == "lower_exposure_concern"
    assert data["outdoor_context"]["is_data_complete"] is True
    # Active mobility must receive lower_exposure_concern
    active_alts = [a for a in data["alternatives"] if a["category"] == "active_mobility"]
    assert any(a["exposure_concern_level"] == "lower_exposure_concern" for a in active_alts)


# ---------------------------------------------------------------------------
# 7. Moderate AQI (51–100) → caution_advised for active, lower_exposure_concern for enclosed
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_us_aqi_moderate_sets_caution_advised(client: TestClient) -> None:
    """When 51 <= us_aqi <= 100, active travel is caution_advised, enclosed transit is lower_exposure_concern."""
    sample_air_data = create_sample_air_data(us_aqi=78, pm2_5=20.0)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "distance_km": 7.0,
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["overall_exposure_concern"] == "caution_advised"
    assert data["recommended_mode_category"] == "enclosed_public_transit"
    for alt in data["alternatives"]:
        if alt["category"] == "active_mobility":
            assert alt["exposure_concern_level"] == "caution_advised"
        if alt["category"] == "public_transit":
            assert alt["exposure_concern_level"] == "lower_exposure_concern"


# ---------------------------------------------------------------------------
# 8. High AQI (> 100) → avoid_outdoor_exertion, enclosed transit prioritized
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_us_aqi_unhealthy_sets_avoid_outdoor_exertion(client: TestClient) -> None:
    """When us_aqi > 100, active travel is avoid_outdoor_exertion and enclosed transit is prioritized."""
    sample_air_data = create_sample_air_data(us_aqi=165, pm2_5=60.0)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "distance_km": 8.0,
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["overall_exposure_concern"] == "avoid_outdoor_exertion"
    assert data["recommended_mode_category"] == "enclosed_public_transit"
    for alt in data["alternatives"]:
        if alt["category"] == "active_mobility":
            assert alt["exposure_concern_level"] == "avoid_outdoor_exertion"


# ---------------------------------------------------------------------------
# 9. Pollutant concentrations are informational only (do not drive classification)
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_pollutant_concentrations_are_informational(client: TestClient) -> None:
    """
    Varying PM2.5, PM10, O3, NO2, CO, SO2 must NOT alter exposure classification.
    Only us_aqi governs classification.
    """
    # Extreme pollutant concentration values but AQI is "Good"
    sample_air_data = create_sample_air_data(
        us_aqi=45,
        pm2_5=14.0,     # Present but concentrations must NOT trigger escalation
        pm10=140.0,     # Very high — informational only
        ozone=135.0,    # Very high — informational only
        nitrogen_dioxide=180.0,  # Very high — informational only
        carbon_monoxide=1200.0,  # Very high — informational only
        sulphur_dioxide=100.0,   # Very high — informational only
    )

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "distance_km": 3.0,
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    # AQI is 45 (Good) so classification is lower_exposure_concern, NOT escalated by concentrations
    assert data["overall_exposure_concern"] == "lower_exposure_concern"
    assert data["outdoor_context"]["is_data_complete"] is True
    # CO and SO2 must be present in outdoor_context (informational)
    assert data["outdoor_context"]["carbon_monoxide"] == 1200.0
    assert data["outdoor_context"]["sulphur_dioxide"] == 100.0


# ---------------------------------------------------------------------------
# 10. Disclaimer validates unverified transit filtration and US AQI labeling
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_disclaimer_content(client: TestClient) -> None:
    """
    Response disclaimer must explicitly state:
    - Transit cabin filtration is unverified
    - US EPA AQI is NOT Indian CPCB NAQI
    - AQI is a model estimate, not a monitoring-station reading
    - Masks do not eliminate risk or filter gaseous pollutants
    """
    sample_air_data = create_sample_air_data(us_aqi=55, pm2_5=14.0)

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", ""):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    disclaimer = res.json()["disclaimer"].lower()
    assert "us epa" in disclaimer
    assert "cpcb" in disclaimer or "naqi" in disclaimer
    assert "filtration" in disclaimer and "verified" in disclaimer
    assert "mask" in disclaimer
    assert "not eliminate" in disclaimer or "do not eliminate" in disclaimer
    assert "model" in disclaimer


# ---------------------------------------------------------------------------
# 11. Fallback on Gemini API error
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_fallback_on_gemini_error(client: TestClient) -> None:
    """Gemini exception triggers deterministic fallback with is_fallback=True."""
    sample_air_data = create_sample_air_data(us_aqi=90, pm2_5=28.0)

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("Gemini service unavailable")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {"latitude": 28.6139, "longitude": 77.2090, "distance_km": 6.0}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Deterministic Sustainability Engine"
    assert data["is_fallback"] is True
    assert data["overall_exposure_concern"] == "caution_advised"
    assert len(data["alternatives"]) >= 2


# ---------------------------------------------------------------------------
# 12. Fallback on invalid JSON from Gemini
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_fallback_on_invalid_json(client: TestClient) -> None:
    """Malformed non-JSON Gemini text safely triggers deterministic fallback."""
    sample_air_data = create_sample_air_data(us_aqi=50, pm2_5=12.0)

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = "Here are my suggestions in natural language without any JSON structure at all."
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["ai_provider"] == "Deterministic Sustainability Engine"
    assert data["is_fallback"] is True


# ---------------------------------------------------------------------------
# 13. Privacy: health_sensitivities never appear in logs
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_privacy_health_sensitivities_not_logged(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    """Verifies health_sensitivities is never emitted in application log output."""
    sample_air_data = create_sample_air_data(us_aqi=112, pm2_5=38.0)

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_async_client.models.generate_content.side_effect = RuntimeError("Simulated failure")
    mock_client.aio.__aenter__.return_value = mock_async_client

    with caplog.at_level(logging.WARNING), patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "health_sensitivities": "severe childhood asthma patient",
        }
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    log_text = caplog.text.lower()
    assert "severe childhood asthma patient" not in log_text
    assert "mock-key" not in log_text


# ---------------------------------------------------------------------------
# 14. Coordinate validation and upstream failure
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_coordinate_validation(client: TestClient) -> None:
    """Out-of-bounds lat/lon return HTTP 422 Unprocessable Entity."""
    res_lat = client.post(
        "/api/v1/sustainable-alternatives/recommend",
        json={"latitude": 95.0, "longitude": 77.2090},
    )
    assert res_lat.status_code == 422

    res_lon = client.post(
        "/api/v1/sustainable-alternatives/recommend",
        json={"latitude": 28.6139, "longitude": 185.0},
    )
    assert res_lon.status_code == 422


def test_sustainable_alternatives_upstream_failure(client: TestClient) -> None:
    """Upstream Open-Meteo failure propagates standardized HTTP 504 error envelope."""
    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        side_effect=AppException(
            status_code=504,
            message="Upstream air quality service timed out",
            error_code="UPSTREAM_TIMEOUT",
        ),
    ):
        payload = {"latitude": 28.6139, "longitude": 77.2090}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 504
    data = res.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_TIMEOUT"


# ---------------------------------------------------------------------------
# 15. Gemini returns invalid category → deterministic fallback alternatives
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_gemini_invalid_category_triggers_fallback(client: TestClient) -> None:
    """
    When Gemini returns an alternative with a category not in the approved allowlist,
    the service must revert to deterministic alternatives (is_fallback remains False at
    the response level, but alternatives are the safe deterministic set).
    """
    sample_air_data = create_sample_air_data(us_aqi=55, pm2_5=14.0)
    mock_gemini_json = {
        "trip_summary": "Conditions are moderate today.",
        "immediate_eco_action": "Take public transit.",
        "alternatives": [
            {
                "title": "Jetpack Commute",
                "category": "jetpack_travel",          # INVALID — not in approved allowlist
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Fly over traffic.",
                "environmental_benefit": "Avoids road congestion.",
                "practical_tradeoffs": "Requires jetpack.",
            },
            {
                "title": "City Metro",
                "category": "public_transit",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Enclosed and efficient.",
                "environmental_benefit": "Cuts per-passenger emissions.",
                "practical_tradeoffs": "Station access required.",
            },
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_gemini_json)
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {"latitude": 28.6139, "longitude": 77.2090, "distance_km": 7.0}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    # All returned alternatives must have only approved categories
    approved_categories = {
        "public_transit", "active_mobility", "carpool_shared",
        "micro_mobility_electric", "trip_consolidation", "digital_remote",
    }
    for alt in data["alternatives"]:
        assert alt["category"] in approved_categories, (
            f"Invalid category found in response: {alt['category']}"
        )
    # The invalid "jetpack_travel" category must not appear in the response
    all_categories = {alt["category"] for alt in data["alternatives"]}
    assert "jetpack_travel" not in all_categories


# ---------------------------------------------------------------------------
# 16. Gemini returns invalid emission tier → deterministic fallback alternatives
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_gemini_invalid_emission_tier_triggers_fallback(client: TestClient) -> None:
    """
    When Gemini returns an alternative with an emission_reduction_tier not in the
    approved allowlist, the service must revert to deterministic alternatives.
    """
    sample_air_data = create_sample_air_data(us_aqi=45, pm2_5=10.0)
    mock_gemini_json = {
        "trip_summary": "Good air quality today.",
        "immediate_eco_action": "Walk if possible.",
        "alternatives": [
            {
                "title": "Walking",
                "category": "active_mobility",
                "emission_reduction_tier": "ultra_zero_emissions",   # INVALID tier
                "suitability_reason": "Zero emissions walk.",
                "environmental_benefit": "No tailpipe emissions.",
                "practical_tradeoffs": "Requires walking shoes.",
            },
            {
                "title": "City Bus",
                "category": "public_transit",
                "emission_reduction_tier": "high_reduction",
                "suitability_reason": "Enclosed and efficient.",
                "environmental_benefit": "Cuts per-passenger emissions.",
                "practical_tradeoffs": "Schedule dependence.",
            },
        ],
    }

    mock_client = MagicMock()
    mock_async_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_gemini_json)
    mock_async_client.models.generate_content.return_value = mock_response
    mock_client.aio.__aenter__.return_value = mock_async_client

    with patch(
        "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
        new_callable=AsyncMock,
        return_value=sample_air_data,
    ), patch.object(settings, "GEMINI_API_KEY", "mock-key"), patch(
        "backend.app.services.sustainable_alternatives_service.genai.Client",
        return_value=mock_client,
    ):
        payload = {"latitude": 28.6139, "longitude": 77.2090, "distance_km": 2.0}
        res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

    assert res.status_code == 200
    data = res.json()
    # All returned emission tiers must be from the approved set
    approved_tiers = {"high_reduction", "moderate_reduction", "low_reduction"}
    for alt in data["alternatives"]:
        assert alt["emission_reduction_tier"] in approved_tiers, (
            f"Invalid emission tier found: {alt['emission_reduction_tier']}"
        )
    # The invalid tier must not appear
    all_tiers = {alt["emission_reduction_tier"] for alt in data["alternatives"]}
    assert "ultra_zero_emissions" not in all_tiers


# ---------------------------------------------------------------------------
# 17. Regression: deterministic environmental benefits contain no quantitative % claims
# ---------------------------------------------------------------------------
def test_sustainable_alternatives_no_quantitative_percentage_in_benefits(client: TestClient) -> None:
    """
    Regression test: deterministic environmental_benefit text must not contain
    percentage claims (e.g. '100%'). Benefits must remain qualitative.
    """
    # Test across all three distance tiers to cover all deterministic branches
    sample_air_data_good = create_sample_air_data(us_aqi=40, pm2_5=8.0)

    for distance in [2.0, 8.0, 20.0]:
        with patch(
            "backend.app.services.sustainable_alternatives_service.air_quality_service.get_current_air_quality",
            new_callable=AsyncMock,
            return_value=sample_air_data_good,
        ), patch.object(settings, "GEMINI_API_KEY", ""):
            payload = {
                "latitude": 28.6139,
                "longitude": 77.2090,
                "distance_km": distance,
            }
            res = client.post("/api/v1/sustainable-alternatives/recommend", json=payload)

        assert res.status_code == 200, f"Expected 200 for distance={distance}"
        data = res.json()

        for alt in data["alternatives"]:
            benefit_text = alt["environmental_benefit"]
            # Must not contain percentage figures
            assert "%" not in benefit_text, (
                f"Quantitative percentage claim found at distance={distance}: {benefit_text!r}"
            )
