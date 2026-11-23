from fastapi.testclient import TestClient


def test_root_health_endpoint(client: TestClient) -> None:
    """Verify that GET /health returns 200, valid status, and expected system metadata."""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["project"] == "AirAware AI"
    assert "version" in data
    assert "environment" in data
    assert "timestamp" in data
    assert "services" in data
    assert "api" in data["services"]
    assert data["services"]["api"]["status"] == "healthy"
    assert "storage" in data["services"]


def test_api_v1_health_endpoint(client: TestClient) -> None:
    """Verify that GET /api/v1/health returns 200 and matches root health check."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["project"] == "AirAware AI"


def test_cors_preflight(client: TestClient) -> None:
    """Verify that CORS preflight requests from authorized local origins are handled correctly."""
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_standardized_404_error(client: TestClient) -> None:
    """Verify that unmapped routes return standardized error payload conforming to error schema."""
    response = client.get("/api/v1/nonexistent-route")
    assert response.status_code == 404
    
    data = response.json()
    assert data["success"] is False
    assert "error" in data
    assert data["error"]["code"] == "HTTP_404"
    assert "Not Found" in data["error"]["message"]

