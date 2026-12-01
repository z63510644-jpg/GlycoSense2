from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def sample():
    return {"age":34,"fasting_glucose":92,"bmi":23.4,"systolic_bp":115,"family_history":False,"smoking":False,"physical_activity":"yes"}

def test_health():
    r=client.get("/api/health")
    assert r.status_code==200 and r.json()["status"]=="ok"

def test_assessment():
    r=client.post("/api/assess",json=sample())
    assert r.status_code==200
    assert r.json()["educational_only"] is True

def test_rejects_invalid_age():
    d=sample(); d["age"]=12
    assert client.post("/api/assess",json=d).status_code==422

def test_rejects_extra_fields():
    d=sample(); d["unexpected"]="no"
    assert client.post("/api/assess",json=d).status_code==422

def test_ml_metrics():
    r=client.get("/api/ml/metrics")
    assert r.status_code==200
    d=r.json()
    assert d["training_records"]==768
    assert len(d["comparison"])==4
    assert 0<=d["metrics"]["roc_auc"]<=1

def test_ml_prediction():
    r=client.post("/api/ml/predict",json={"age":34,"glucose":112,"bmi":27.4})
    assert r.status_code==200
    d=r.json()
    assert d["prediction"] in {0,1}
    assert 0<=d["model_score"]<=100
    assert d["training_records"]==768

def test_ml_rejects_age_outside_dataset_range():
    r=client.post("/api/ml/predict",json={"age":19,"glucose":112,"bmi":27.4})
    assert r.status_code==422
