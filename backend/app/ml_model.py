from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split, StratifiedShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "diabetes.csv"
FEATURES = ["Glucose", "BMI", "Age"]
TARGET = "Outcome"
SEED = 42


def _build_model() -> Pipeline:
    # A single lightweight model avoids running 20 cross-validation fits on
    # the first serverless request. The fitted model is cached per instance.
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=500, class_weight="balanced", random_state=SEED)),
    ])


def _load_data():
    frame = pd.read_csv(DATA_PATH)
    if not set(FEATURES + [TARGET]).issubset(frame.columns):
        raise RuntimeError("Training dataset is missing required columns.")
    frame = frame[FEATURES + [TARGET]].copy()
    for col in ("Glucose", "BMI"):
        frame.loc[frame[col] == 0, col] = np.nan
    frame = frame.dropna(subset=[TARGET])
    return frame[FEATURES].astype(float), frame[TARGET].astype(int)


@lru_cache(maxsize=1)
def _bundle():
    x, y = _load_data()
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.20, random_state=SEED, stratify=y
    )
    model = _build_model()
    model.fit(x_train, y_train)
    pred = model.predict(x_test)
    proba = model.predict_proba(x_test)[:, 1]
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
    }
    # Refit on all available rows after holdout evaluation.
    model.fit(x, y)
    return {
        "model": model,
        "model_name": "Logistic Regression",
        "metrics": metrics,
        "training_records": int(len(x)),
    }


def get_model_info():
    b = _bundle()
    return {
        "model_name": b["model_name"],
        "metrics": b["metrics"],
        "comparison": [],
        "training_records": b["training_records"],
        "features": FEATURES,
        "dataset_name": "Pima Indians Diabetes Dataset",
        "notes": {
            "en": "Educational demonstration only. The model uses 2-hour oral glucose tolerance test glucose, BMI, and age. The dataset contains 768 women aged 21 or older from the Pima Indian community. This is not a diagnosis or an individual's clinical risk estimate and may not generalize to other populations.",
            "ar": "للتوضيح التعليمي فقط. يستخدم النموذج قياس الجلوكوز في اختبار التحمل بعد ساعتين، ومؤشر كتلة الجسم، والعمر. تضم مجموعة البيانات 768 امرأة من شعب البيما بعمر 21 عامًا فأكثر. النتيجة ليست تشخيصًا أو تقديرًا طبيًا لخطر الإصابة لدى الفرد، وقد لا تنطبق على مجموعات سكانية أخرى."
        }
    }


def predict_diabetes(*, age: int, glucose: float, bmi: float):
    b = _bundle()
    sample = pd.DataFrame(
        [{"Glucose": float(glucose), "BMI": float(bmi), "Age": int(age)}],
        columns=FEATURES,
    )
    prediction = int(b["model"].predict(sample)[0])
    score = float(b["model"].predict_proba(sample)[0][1] * 100)
    info = get_model_info()
    return {
        "prediction": prediction,
        "model_score": round(score, 1),
        "model_name": b["model_name"],
        "metrics": info["metrics"],
        "comparison": info["comparison"],
        "training_records": b["training_records"],
        "dataset_name": info["dataset_name"],
        "notes": info["notes"],
    }


@lru_cache(maxsize=1)
def get_stability_report():
    """Run 1,000 repeated stratified holdout evaluations; cache per process."""
    x, y = _load_data()
    splitter = StratifiedShuffleSplit(n_splits=1000, test_size=0.20, random_state=2026)
    metric_values = {name: [] for name in ("accuracy", "precision", "recall", "f1", "roc_auc")}
    for train_idx, test_idx in splitter.split(x, y):
        x_train, x_test = x.iloc[train_idx], x.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
        model = _build_model()
        model.fit(x_train, y_train)
        predictions = model.predict(x_test)
        probabilities = model.predict_proba(x_test)[:, 1]
        metric_values["accuracy"].append(float(accuracy_score(y_test, predictions)))
        metric_values["precision"].append(float(precision_score(y_test, predictions, zero_division=0)))
        metric_values["recall"].append(float(recall_score(y_test, predictions, zero_division=0)))
        metric_values["f1"].append(float(f1_score(y_test, predictions, zero_division=0)))
        metric_values["roc_auc"].append(float(roc_auc_score(y_test, probabilities)))

    summary = {}
    for name, values in metric_values.items():
        array = np.asarray(values, dtype=float)
        summary[name] = {
            "mean": round(float(np.mean(array)), 4),
            "std": round(float(np.std(array, ddof=1)), 4),
            "min": round(float(np.min(array)), 4),
            "max": round(float(np.max(array)), 4),
        }
    return {
        "runs": 1000,
        "training_records": int(len(x)),
        "test_fraction": 0.20,
        "split_method": "Repeated stratified random holdout",
        "random_seed": 2026,
        "metrics": summary,
        "caveat": "These are 1,000 overlapping resamples of the same 768-row dataset, not 1,000 independent datasets or external clinical validations.",
    }
