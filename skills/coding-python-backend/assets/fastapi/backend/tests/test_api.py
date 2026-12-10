import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_health_and_readiness():
    with TestClient(app) as client:
        assert client.get("/api/health").json() == {"status": "ok"}
        assert client.get("/api/ready").json() == {"status": "ready"}


def test_echo_trims_the_message():
    with TestClient(app) as client:
        response = client.post("/api/echo", json={"message": " Hello "})
        assert response.status_code == 200
        assert response.json() == {"message": "Hello"}


@pytest.mark.parametrize("message", [" ", "x" * 201, None])
def test_echo_rejects_invalid_messages(message):
    with TestClient(app) as client:
        assert client.post("/api/echo", json={"message": message}).status_code == 422
