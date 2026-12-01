from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "diabetes.csv"
FEATURES = ["Glucose", "BMI", "Age"]
TARGET = "Outcome"
SEED = 42

def _pipe(model: Any) -> Pipeline:
    return Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("classifier", model)])

def _candidates() -> dict[str, Pipeline]:
    return {
        "Logistic Regression": _pipe(LogisticRegression(max_iter=2000, class_weight="balanced", random_state=SEED)),
        "Random Forest": _pipe(RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=3, class_weight="balanced", random_state=SEED, n_jobs=1)),
        "Decision Tree": _pipe(DecisionTreeClassifier(max_depth=4, min_samples_leaf=5, class_weight="balanced", random_state=SEED)),
        "K-Nearest Neighbors": _pipe(KNeighborsClassifier(n_neighbors=11)),
    }

def _load_data():
    frame = pd.read_csv(DATA_PATH)
    if not set(FEATURES + [TARGET]).issubset(frame.columns):
        raise RuntimeError("Training dataset is missing required columns.")
    frame = frame[FEATURES + [TARGET]].copy()
    # Zero is used as a missing-value marker for glucose and BMI in this dataset.
    for col in ("Glucose", "BMI"):
        frame.loc[frame[col] == 0, col] = np.nan
    frame = frame.dropna(subset=[TARGET])
    return frame[FEATURES].astype(float), frame[TARGET].astype(int)

@lru_cache(maxsize=1)
def _bundle():
    x, y = _load_data()
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.20, random_state=SEED, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    candidates = _candidates()
    cv_means, comparison = {}, []
    for name, model in candidates.items():
        scores = cross_val_score(model, x_train, y_train, cv=cv, scoring="roc_auc", n_jobs=1)
        cv_means[name] = float(np.mean(scores))
        comparison.append({"model": name, "cv_roc_auc": round(float(np.mean(scores)), 4), "cv_std": round(float(np.std(scores)), 4)})
    best_name = max(cv_means, key=cv_means.get)
    selected = candidates[best_name]
    selected.fit(x_train, y_train)
    pred = selected.predict(x_test)
    proba = selected.predict_proba(x_test)[:, 1]
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
    }
    selected.fit(x, y)
    comparison.sort(key=lambda item: item["cv_roc_auc"], reverse=True)
    return {"model": selected, "model_name": best_name, "metrics": metrics, "comparison": comparison, "training_records": int(len(x))}

def get_model_info():
    b = _bundle()
    return {
        "model_name": b["model_name"], "metrics": b["metrics"], "comparison": b["comparison"],
        "training_records": b["training_records"], "features": FEATURES,
        "dataset_name": "Pima Indians Diabetes Dataset",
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
        "training_records": b["training_records"], "dataset_name": info["dataset_name"], "notes": info["notes"]
    }
