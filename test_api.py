from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def sample():
    return {
        "age": 34,
        "fasting_glucose": 92,
        "bmi": 23.4,
        "systolic_bp": 115,
        "family_history": False,
        "smoking": False,
        "physical_activity": "yes",
    }


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_assessment():
    response = client.post("/api/assess", json=sample())
    assert response.status_code == 200
    data = response.json()
    assert data["educational_only"] is True
    assert data["band"] in {"lower", "middle", "higher"}


def test_rejects_invalid_age():
    data = sample()
    data["age"] = 12
    assert client.post("/api/assess", json=data).status_code == 422


def test_rejects_extra_fields():
    data = sample()
    data["unexpected"] = "not allowed"
    assert client.post("/api/assess", json=data).status_code == 422
