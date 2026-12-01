from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def sample():
    return {"age":34,"glucose_2h":92,"bmi":23.4,"systolic_bp":115,"family_history":False,"smoking":False,"physical_activity":"yes"}

def test_health():
    r=client.get("/api/health")
    assert r.status_code==200 and r.json()["status"]=="ok"

def test_assessment():
    r=client.post("/api/assess",json=sample())
    assert r.status_code==200 and r.json()["educational_only"] is True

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
    assert d["model_name"]=="Logistic Regression"
    expected={"Logistic Regression","Random Forest","SVM","KNN","Decision Tree"}
    assert {m["model_name"] for m in d["comparison"]}==expected
    assert len(d["comparison"])==5
    metrics={"accuracy","precision","recall","f1","roc_auc"}
    for model in d["comparison"]:
        assert metrics.issubset(model["metrics"])
        assert all(0 <= model["metrics"][k] <= 1 for k in metrics)
        cm=model["confusion_matrix"]
        assert cm["labels"]==[0,1] and len(cm["matrix"])==2
        assert all(len(row)==2 for row in cm["matrix"])
        assert sum(map(sum,cm["matrix"]))==d["test_records"]
        roc=model["roc_curve_points"]
        assert len(roc["fpr"])==len(roc["tpr"])>=2
        assert all(0 <= p <= 1 for p in roc["fpr"]+roc["tpr"])

def test_ml_prediction():
    r=client.post("/api/ml/predict",json={"age":34,"glucose":112,"bmi":27.4})
    assert r.status_code==200
    d=r.json()
    assert d["prediction"] in {0,1} and 0<=d["model_score"]<=100
    assert d["training_records"]==768 and len(d["comparison"])==5

def test_ml_rejects_age_outside_dataset_range():
    r=client.post("/api/ml/predict",json={"age":19,"glucose":112,"bmi":27.4})
    assert r.status_code==422

def test_clinical_hba1c_diabetes_range_requires_confirmation():
    r=client.post("/api/clinical/interpret",json={"age":42,"hba1c":6.5})
    assert r.status_code==200
    d=r.json()
    assert d["overall"]=="diabetes_range_requires_confirmation"
    assert d["confirmation_required"] is True and d["educational_only"] is True

def test_clinical_fasting_glucose_prediabetes_range():
    r=client.post("/api/clinical/interpret",json={"age":42,"fasting_glucose":112})
    assert r.status_code==200
    assert r.json()["tests"][0]["category"]=="prediabetes_range"

def test_clinical_ogtt_below_threshold():
    r=client.post("/api/clinical/interpret",json={"age":42,"ogtt_2h":120})
    assert r.status_code==200 and r.json()["overall"]=="below_thresholds"

def test_clinical_requires_at_least_one_lab():
    assert client.post("/api/clinical/interpret",json={"age":42}).status_code==422

def test_assessment_allows_laboratory_result_to_be_absent():
    d=sample(); d["glucose_2h"]=None
    assert client.post("/api/assess",json=d).status_code==200
