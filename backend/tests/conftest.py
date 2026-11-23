import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Ensure both workspace root and backend directory are in python sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
backend_dir = root_dir / "backend"
for path in (str(root_dir), str(backend_dir)):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.app.main import app


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Fixture providing an HTTP test client instance."""
    with TestClient(app) as test_client:
        yield test_client

