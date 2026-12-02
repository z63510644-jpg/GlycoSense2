from fastapi.testclient import TestClient

from app.main import app
from app.ml_model import FEATURES, ZERO_AS_MISSING, _load_data


client = TestClient(app)


def sample_assessment() -> dict:
    return {
        "age": 34,
        "glucose_2h": 92,
        "bmi": 23.4,
        "systolic_bp": 115,
        "family_history": False,
        "smoking": False,
        "physical_activity": "yes",
    }


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_assessment_returns_educational_result() -> None:
    response = client.post("/api/assess", json=sample_assessment())

    assert response.status_code == 200
    assert response.json()["educational_only"] is True


def test_assessment_rejects_invalid_age() -> None:
    payload = sample_assessment()
    payload["age"] = 12

    response = client.post("/api/assess", json=payload)

    assert response.status_code == 422


def test_assessment_rejects_unexpected_fields() -> None:
    payload = sample_assessment()
    payload["unexpected"] = "not allowed"

    response = client.post("/api/assess", json=payload)

    assert response.status_code == 422


def test_ml_metrics_include_all_six_tuned_models_and_eight_features() -> None:
    response = client.get("/api/ml/metrics")

    assert response.status_code == 200
    data = response.json()
    assert data["training_records"] == 768
    assert data["features"] == FEATURES
    assert len(data["features"]) == 8
    assert data["evaluation"]["cv_folds"] == 5
    assert data["evaluation"]["scoring"] == "roc_auc"
    assert data["model_name"] == "Logistic Regression"

    expected_models = {
        "Logistic Regression",
        "Random Forest",
        "SVM",
        "KNN",
        "Decision Tree",
        "Gradient Boosting",
    }
    assert {model["model_name"] for model in data["comparison"]} == expected_models
    assert len(data["comparison"]) == 6

    expected_metrics = {"accuracy", "precision", "recall", "f1", "roc_auc"}
    for model in data["comparison"]:
        metrics = model["metrics"]
        assert expected_metrics.issubset(metrics)
        assert all(0 <= metrics[key] <= 1 for key in expected_metrics)

        confusion = model["confusion_matrix"]
        assert confusion["labels"] == [0, 1]
        assert len(confusion["matrix"]) == 2
        assert all(len(row) == 2 for row in confusion["matrix"])
        assert sum(map(sum, confusion["matrix"])) == data["test_records"]

        roc = model["roc_curve_points"]
        assert len(roc["fpr"]) == len(roc["tpr"]) >= 2
        assert all(0 <= point <= 1 for point in roc["fpr"] + roc["tpr"])


def test_ml_prediction_returns_expected_fields() -> None:
    response = client.post(
        "/api/ml/predict",
        json={"pregnancies": 2, "glucose": 112, "blood_pressure": 72, "skin_thickness": 24, "insulin": 100, "bmi": 27.4, "diabetes_pedigree_function": 0.35, "age": 34},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["prediction"] in {0, 1}
    assert 0 <= data["model_score"] <= 100
    assert data["training_records"] == 768
    assert len(data["comparison"]) == 6


def test_ml_prediction_rejects_age_outside_dataset_range() -> None:
    response = client.post(
        "/api/ml/predict",
        json={"pregnancies": 2, "glucose": 112, "blood_pressure": 72, "skin_thickness": 24, "insulin": 100, "bmi": 27.4, "diabetes_pedigree_function": 0.35, "age": 19},
    )

    assert response.status_code == 422


def test_clinical_hba1c_threshold_requires_confirmation() -> None:
    response = client.post(
        "/api/clinical/interpret",
        json={"age": 42, "hba1c": 6.5},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["overall"] == "diabetes_range_requires_confirmation"
    assert data["confirmation_required"] is True
    assert data["educational_only"] is True


def test_clinical_fasting_glucose_prediabetes_range() -> None:
    response = client.post(
        "/api/clinical/interpret",
        json={"age": 42, "fasting_glucose": 112},
    )

    assert response.status_code == 200
    assert response.json()["tests"][0]["category"] == "prediabetes_range"


def test_clinical_ogtt_below_threshold() -> None:
    response = client.post(
        "/api/clinical/interpret",
        json={"age": 42, "ogtt_2h": 120},
    )

    assert response.status_code == 200
    assert response.json()["overall"] == "below_thresholds"


def test_clinical_interpretation_requires_at_least_one_result() -> None:
    response = client.post("/api/clinical/interpret", json={"age": 42})

    assert response.status_code == 422


def test_assessment_allows_missing_glucose_measurement() -> None:
    payload = sample_assessment()
    payload["glucose_2h"] = None

    response = client.post("/api/assess", json=payload)

    assert response.status_code == 200



def test_ml_prediction_accepts_partial_inputs_and_imputes_missing_pima_features() -> None:
    response = client.post(
        "/api/ml/predict",
        json={"age": 34, "glucose": 112, "bmi": 27.4},
    )

    assert response.status_code == 200
    assert response.json()["prediction"] in {0, 1}


def test_all_eight_pima_features_and_zero_missing_rules() -> None:
    features, target = _load_data()

    assert list(features.columns) == FEATURES
    assert len(FEATURES) == 8
    assert len(target) == 768
    for column in ZERO_AS_MISSING:
        assert not (features[column].dropna() == 0).any()
