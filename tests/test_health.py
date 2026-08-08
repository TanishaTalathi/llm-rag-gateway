# Minimal smoke test: confirms the FastAPI app boots and /health responds
# correctly. This is the test the Jenkins "Test" stage runs before anything
# gets built or deployed.
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
