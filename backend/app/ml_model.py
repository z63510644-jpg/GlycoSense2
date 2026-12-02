from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split, StratifiedShuffleSplit
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "diabetes.csv"
FEATURES = ["Glucose", "BMI", "Age"]
TARGET = "Outcome"
SEED = 42
TEST_SIZE = 0.20

def _load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")
    frame = pd.read_csv(DATA_PATH)
    if not set(FEATURES + [TARGET]).issubset(frame.columns):
        raise RuntimeError("Training dataset is missing required columns.")
    frame = frame[FEATURES + [TARGET]].copy()
    for col in ("Glucose", "BMI"):
        frame.loc[frame[col] == 0, col] = np.nan
    frame = frame.dropna(subset=[TARGET])
    return frame[FEATURES].astype(float), frame[TARGET].astype(int)

def _build_models():
    estimators = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=SEED),
        "Random Forest": RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=SEED, n_jobs=-1),
        "SVM": SVC(kernel="rbf", C=1.0, probability=True, class_weight="balanced", random_state=SEED),
        "KNN": KNeighborsClassifier(n_neighbors=7, weights="distance"),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=5, class_weight="balanced", random_state=SEED),
        "Gradient Boosting": GradientBoostingClassifier(random_state=SEED),
    }
    return {name: Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("classifier", estimator)]) for name, estimator in estimators.items()}

def _metrics(y_true, pred, score):
    return {
        "accuracy": round(float(accuracy_score(y_true, pred)), 4),
        "precision": round(float(precision_score(y_true, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, score)), 4),
    }

def _roc_points(y_true, score, max_points=150):
    fpr, tpr, thresholds = roc_curve(y_true, score)
    if len(fpr) > max_points:
        idx = np.linspace(0, len(fpr)-1, max_points, dtype=int)
        fpr, tpr, thresholds = fpr[idx], tpr[idx], thresholds[idx]
    return {
        "fpr": [round(float(v), 6) for v in fpr],
        "tpr": [round(float(v), 6) for v in tpr],
        "thresholds": [None if not np.isfinite(v) else round(float(v), 6) for v in thresholds],
    }

def evaluate_models() -> dict[str, Any]:
    """Fit and compare all models on one shared stratified holdout split."""
    x, y = _load_data()
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=TEST_SIZE, random_state=SEED, stratify=y)
    results, fitted = {}, {}
    for name, model in _build_models().items():
        model.fit(x_train, y_train)
        pred = model.predict(x_test)
        score = model.predict_proba(x_test)[:, 1]
        cm = confusion_matrix(y_test, pred, labels=[0, 1])
        results[name] = {
            "metrics": _metrics(y_test, pred, score),
            "confusion_matrix": {"labels": [0, 1], "matrix": cm.astype(int).tolist()},
            "roc_curve_points": _roc_points(y_test, score),
        }
        fitted[name] = model

    tuned_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", GradientBoostingClassifier(random_state=SEED)),
    ])
    parameter_grid = {
        "classifier__n_estimators": [100, 200],
        "classifier__learning_rate": [0.03, 0.1],
        "classifier__max_depth": [2, 3],
        "classifier__subsample": [0.8, 1.0],
    }
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    search = GridSearchCV(tuned_pipeline, parameter_grid, scoring="roc_auc", cv=cv, n_jobs=-1, refit=True)
    search.fit(x_train, y_train)
    tuned_model = search.best_estimator_
    tuned_pred = tuned_model.predict(x_test)
    tuned_score = tuned_model.predict_proba(x_test)[:, 1]
    tuned_cm = confusion_matrix(y_test, tuned_pred, labels=[0, 1])
    results["Gradient Boosting (Tuned)"] = {
        "metrics": _metrics(y_test, tuned_pred, tuned_score),
        "confusion_matrix": {"labels": [0, 1], "matrix": tuned_cm.astype(int).tolist()},
        "roc_curve_points": _roc_points(y_test, tuned_score),
    }
    fitted["Gradient Boosting (Tuned)"] = tuned_model
    return {
        "results": results, "models": fitted, "x_test": x_test, "y_test": y_test,
        "training_records": int(len(x)), "test_records": int(len(x_test)),
        "gradient_boosting_best_params": {key.replace("classifier__", ""): value for key, value in search.best_params_.items()},
        "gradient_boosting_best_cv_roc_auc": round(float(search.best_score_), 4),
    }

@lru_cache(maxsize=1)
def _bundle():
    evaluated = evaluate_models()
    x, y = _load_data()
    primary = evaluated["models"]["Logistic Regression"]
    primary.fit(x, y)
    comparison = [{"model_name": name, **item} for name, item in evaluated["results"].items()]
    return {
        "model": primary, "model_name": "Logistic Regression",
        "metrics": evaluated["results"]["Logistic Regression"]["metrics"],
        "comparison": comparison, "training_records": evaluated["training_records"],
        "test_records": evaluated["test_records"],
    }

def get_model_info():
    b = _bundle()
    return {
        "model_name": b["model_name"], "metrics": b["metrics"], "comparison": b["comparison"],
        "training_records": b["training_records"], "test_records": b["test_records"],
        "features": FEATURES, "dataset_name": "Pima Indians Diabetes Dataset",
        "evaluation": {"method": "Single stratified train/test holdout", "test_size": TEST_SIZE, "random_state": SEED, "positive_class": 1},
        "notes": {
            "en": "Educational demonstration only. The model uses 2-hour oral glucose tolerance test glucose, BMI, and age. The dataset contains 768 women aged 21 or older from the Pima Indian community. This is not a diagnosis or an individual's clinical risk estimate and may not generalize to other populations.",
            "ar": "للتوضيح التعليمي فقط. يستخدم النموذج قياس الجلوكوز في اختبار التحمل بعد ساعتين، ومؤشر كتلة الجسم، والعمر. تضم مجموعة البيانات 768 امرأة من شعب البيما بعمر 21 عامًا فأكثر. النتيجة ليست تشخيصًا أو تقديرًا طبيًا لخطر الإصابة لدى الفرد، وقد لا تنطبق على مجموعات سكانية أخرى."
        }
    }

def predict_diabetes(*, age: int, glucose: float, bmi: float):
    b = _bundle()
    sample = pd.DataFrame([{"Glucose": float(glucose), "BMI": float(bmi), "Age": int(age)}], columns=FEATURES)
    prediction = int(b["model"].predict(sample)[0])
    score = float(b["model"].predict_proba(sample)[0][1] * 100)
    info = get_model_info()
    return {
        "prediction": prediction, "model_score": round(score, 1), "model_name": b["model_name"],
        "metrics": info["metrics"], "comparison": info["comparison"],
        "training_records": b["training_records"], "dataset_name": info["dataset_name"], "notes": info["notes"],
    }

@lru_cache(maxsize=1)
def get_stability_report():
    x, y = _load_data()
    splitter = StratifiedShuffleSplit(n_splits=1000, test_size=TEST_SIZE, random_state=2026)
    values = {key: [] for key in ("accuracy", "precision", "recall", "f1", "roc_auc")}
    for train_idx, test_idx in splitter.split(x, y):
        model = _build_models()["Logistic Regression"]
        model.fit(x.iloc[train_idx], y.iloc[train_idx])
        yt = y.iloc[test_idx]
        pred = model.predict(x.iloc[test_idx])
        score = model.predict_proba(x.iloc[test_idx])[:, 1]
        for key, value in _metrics(yt, pred, score).items():
            values[key].append(value)
    summary = {}
    for key, items in values.items():
        arr = np.asarray(items, dtype=float)
        summary[key] = {"mean": round(float(arr.mean()), 4), "std": round(float(arr.std(ddof=1)), 4), "min": round(float(arr.min()), 4), "max": round(float(arr.max()), 4)}
    return {
        "runs": 1000, "training_records": int(len(x)), "test_fraction": TEST_SIZE,
        "split_method": "Repeated stratified random holdout", "random_seed": 2026, "metrics": summary,
        "caveat": "These are 1,000 overlapping resamples of the same dataset, not independent datasets or external clinical validations."
    }
