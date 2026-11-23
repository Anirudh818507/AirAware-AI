from unittest.mock import AsyncMock, patch
import httpx
import pytest
from fastapi.testclient import TestClient

MOCK_OPEN_METEO_SUCCESS_PAYLOAD = {
    "latitude": 28.599998,
    "longitude": 77.20001,
    "generationtime_ms": 0.45,
    "utc_offset_seconds": 19800,
    "timezone": "Asia/Kolkata",
    "timezone_abbreviation": "GMT+5:30",
    "elevation": 221.0,
    "current_units": {
        "time": "iso8601",
        "interval": "seconds",
        "pm2_5": "μg/m³",
        "pm10": "μg/m³",
        "carbon_monoxide": "μg/m³",
        "nitrogen_dioxide": "μg/m³",
        "sulphur_dioxide": "μg/m³",
        "ozone": "μg/m³",
        "european_aqi": "EAQI",
        "us_aqi": "USAQI",
    },
    "current": {
        "time": "2026-11-23T10:30",
        "interval": 3600,
        "pm2_5": 106.9,
        "pm10": 107.6,
        "carbon_monoxide": 1302.0,
        "nitrogen_dioxide": 21.6,
        "sulphur_dioxide": 33.8,
        "ozone": 117.0,
        "european_aqi": 87,
        "us_aqi": 189,
    },
}

MOCK_OPEN_METEO_NULL_POLLUTANTS_PAYLOAD = {
    "latitude": 28.6,
    "longitude": 77.2,
    "utc_offset_seconds": 19800,
    "timezone": "Asia/Kolkata",
    "timezone_abbreviation": "GMT+5:30",
    "elevation": 220.0,
    "current_units": {
        "time": "iso8601",
        "pm2_5": "μg/m³",
        "pm10": "μg/m³",
        "carbon_monoxide": "μg/m³",
        "nitrogen_dioxide": "μg/m³",
        "sulphur_dioxide": "μg/m³",
        "ozone": "μg/m³",
        "european_aqi": "EAQI",
        "us_aqi": "USAQI",
    },
    "current": {
        "time": "2026-11-23T11:00",
        "pm2_5": 45.2,
        "pm10": None,
        "carbon_monoxide": None,
        "nitrogen_dioxide": 18.4,
        "sulphur_dioxide": None,
        "ozone": 52.0,
        "european_aqi": None,
        "us_aqi": 85,
    },
}


def test_get_air_quality_success(client: TestClient) -> None:
    """Verify that GET /api/v1/air-quality returns 200 with complete data structure."""
    mock_response = httpx.Response(
        status_code=200,
        json=MOCK_OPEN_METEO_SUCCESS_PAYLOAD,
        request=httpx.Request("GET", "https://air-quality-api.open-meteo.com/v1/air-quality"),
    )

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_response):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 200
    data = response.json()

    # Requested coordinates
    assert data["coordinates"]["latitude"] == pytest.approx(28.6139)
    assert data["coordinates"]["longitude"] == pytest.approx(77.2090)

    # Grid coordinates & elevation
    assert data["grid_coordinates"]["latitude"] == pytest.approx(28.599998)
    assert data["grid_coordinates"]["longitude"] == pytest.approx(77.20001)
    assert data["grid_coordinates"]["elevation"] == pytest.approx(221.0)

    # Time & Timezone
    assert data["timestamp"] == "2026-11-23T10:30"
    assert data["timezone"] == "Asia/Kolkata"
    assert data["timezone_abbreviation"] == "GMT+5:30"
    assert data["utc_offset_seconds"] == 19800

    # Criteria pollutants
    assert data["pollutants"]["pm2_5"] == 106.9
    assert data["pollutants"]["pm10"] == 107.6
    assert data["pollutants"]["carbon_monoxide"] == 1302.0
    assert data["pollutants"]["nitrogen_dioxide"] == 21.6
    assert data["pollutants"]["sulphur_dioxide"] == 33.8
    assert data["pollutants"]["ozone"] == 117.0

    # Indices
    assert data["indices"]["european_aqi"] == 87
    assert data["indices"]["us_aqi"] == 189

    # Units
    assert data["units"]["pm2_5"] == "μg/m³"
    assert data["units"]["us_aqi"] == "USAQI"

    # Attribution & Disclaimers
    assert data["attribution"]["provider"] == "Open-Meteo Air Quality API"
    assert "CAMS" in data["attribution"]["data_source"]
    assert data["attribution"]["is_model_estimate"] is True
    assert "CPCB" in data["attribution"]["disclaimer"]


@pytest.mark.parametrize(
    "lat,lon",
    [
        (95.0, 77.2),    # Latitude > 90
        (-91.0, 77.2),   # Latitude < -90
        (28.6, 185.0),   # Longitude > 180
        (28.6, -185.0),  # Longitude < -180
    ],
)
def test_get_air_quality_invalid_coordinates(client: TestClient, lat: float, lon: float) -> None:
    """Verify that out-of-bounds coordinates return HTTP 422 with standardized validation error."""
    response = client.get(f"/api/v1/air-quality?latitude={lat}&longitude={lon}")
    assert response.status_code == 422

    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "Request validation failed" in data["error"]["message"]


def test_get_air_quality_missing_query_parameters(client: TestClient) -> None:
    """Verify that missing query parameters return HTTP 422."""
    response = client.get("/api/v1/air-quality")
    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_get_air_quality_timeout(client: TestClient) -> None:
    """Verify that external API timeout returns HTTP 504 with standardized error payload."""
    with patch(
        "httpx.AsyncClient.get",
        new_callable=AsyncMock,
        side_effect=httpx.TimeoutException("Connection timed out"),
    ):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 504
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_TIMEOUT"
    assert "timed out" in data["error"]["message"]


def test_get_air_quality_missing_pollutant_values(client: TestClient) -> None:
    """Verify that null/missing values in external response are preserved as null without crash."""
    mock_response = httpx.Response(
        status_code=200,
        json=MOCK_OPEN_METEO_NULL_POLLUTANTS_PAYLOAD,
        request=httpx.Request("GET", "https://air-quality-api.open-meteo.com/v1/air-quality"),
    )

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_response):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 200
    data = response.json()

    assert data["pollutants"]["pm2_5"] == 45.2
    assert data["pollutants"]["pm10"] is None
    assert data["pollutants"]["carbon_monoxide"] is None
    assert data["pollutants"]["nitrogen_dioxide"] == 18.4
    assert data["pollutants"]["sulphur_dioxide"] is None
    assert data["pollutants"]["ozone"] == 52.0
    assert data["indices"]["european_aqi"] is None
    assert data["indices"]["us_aqi"] == 85


def test_get_air_quality_upstream_http_error(client: TestClient) -> None:
    """Verify that upstream 500 error returns HTTP 502 with standardized error."""
    mock_response = httpx.Response(
        status_code=500,
        request=httpx.Request("GET", "https://air-quality-api.open-meteo.com/v1/air-quality"),
    )

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_response):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 502
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_SERVICE_ERROR"


def test_get_air_quality_upstream_network_failure(client: TestClient) -> None:
    """Verify that connection failure returns HTTP 502 with UPSTREAM_CONNECTION_ERROR."""
    with patch(
        "httpx.AsyncClient.get",
        new_callable=AsyncMock,
        side_effect=httpx.ConnectError("Failed to connect"),
    ):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 502
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "UPSTREAM_CONNECTION_ERROR"


def test_get_air_quality_missing_current_data(client: TestClient) -> None:
    """Verify that missing 'current' payload returns HTTP 502 DATA_UNAVAILABLE."""
    empty_payload = {
        "latitude": 28.6,
        "longitude": 77.2,
        # 'current' key is absent
    }
    mock_response = httpx.Response(
        status_code=200,
        json=empty_payload,
        request=httpx.Request("GET", "https://air-quality-api.open-meteo.com/v1/air-quality"),
    )

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_response):
        response = client.get("/api/v1/air-quality?latitude=28.6139&longitude=77.2090")

    assert response.status_code == 502
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "DATA_UNAVAILABLE"

