from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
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
