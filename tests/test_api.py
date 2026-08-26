from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_login_success():
    response = client.post(
        "/login",
        json={
            "username": "admin",
            "password": "pyredisx123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_failure():
    response = client.post(
        "/login",
        json={
            "username": "admin",
            "password": "wrong-password"
        }
    )

    assert response.status_code == 401


def test_metrics_requires_auth():
    response = client.get("/metrics")

    assert response.status_code in (401, 403)