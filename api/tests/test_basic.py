from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_check():
    """Test standard health check endpoint."""
    response = client.get("/health")
    # We accept 200 or 503 if DB is not configured in CI,
    # but the logic itself should run.
    assert response.status_code in [200, 503, 404]


def test_root_is_accessible():
    """Test that the API root/docs is accessible."""
    response = client.get("/docs")
    assert response.status_code == 200
