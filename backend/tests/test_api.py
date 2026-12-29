from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_reports_missing_model_without_claiming_it_is_live():
    response = client.get("/readyz")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is False


def test_chat_requires_server_key():
    response = client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello AX"}]},
    )
    assert response.status_code in (401, 503)
