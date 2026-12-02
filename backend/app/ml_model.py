from __future__ import annotations
from functools import lru_cache
import joblib
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, train_test_split, StratifiedShuffleSplit
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "diabetes.csv"
MODEL_BUNDLE_PATH = Path(__file__).resolve().parent / "model_bundle.joblib"
FEATURES = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
ZERO_AS_MISSING = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
TARGET, SEED, TEST_SIZE = "Outcome", 42, 0.20
CV_FOLDS, SEARCH_ITERATIONS = 5, 12

def _load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")
    frame = pd.read_csv(DATA_PATH)
    if not set(FEATURES + [TARGET]).issubset(frame.columns):
        raise RuntimeError("Training dataset is missing required Pima columns.")
    frame = frame[FEATURES + [TARGET]].copy()
    for col in ZERO_AS_MISSING:
        frame.loc[frame[col] == 0, col] = np.nan
    frame = frame.dropna(subset=[TARGET])
    return frame[FEATURES].astype(float), frame[TARGET].astype(int)

def _pipeline(estimator):
    return Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("classifier", estimator)])

def _search_spaces():
    return {
        "Logistic Regression": (LogisticRegression(max_iter=3000, random_state=SEED), {
            "classifier__C": loguniform(0.01, 100), "classifier__class_weight": [None, "balanced"], "classifier__solver": ["lbfgs", "liblinear"]}),
        "Random Forest": (RandomForestClassifier(random_state=SEED, n_jobs=1), {
            "classifier__n_estimators": randint(150, 601), "classifier__max_depth": [None, 4, 6, 8, 12],
            "classifier__min_samples_split": randint(2, 12), "classifier__min_samples_leaf": randint(1, 6),
            "classifier__max_features": ["sqrt", 0.8, 1.0], "classifier__class_weight": [None, "balanced"]}),
        "SVM": (SVC(probability=True, random_state=SEED), {
            "classifier__C": loguniform(0.05, 100), "classifier__gamma": ["scale", "auto", 0.01, 0.1],
            "classifier__class_weight": [None, "balanced"]}),
        "KNN": (KNeighborsClassifier(), {
            "classifier__n_neighbors": randint(3, 41), "classifier__weights": ["uniform", "distance"], "classifier__p": [1, 2]}),
        "Decision Tree": (DecisionTreeClassifier(random_state=SEED), {
            "classifier__max_depth": [None, 3, 5, 7, 10, 14], "classifier__min_samples_split": randint(2, 16),
            "classifier__min_samples_leaf": randint(1, 10), "classifier__class_weight": [None, "balanced"],
            "classifier__criterion": ["gini", "entropy", "log_loss"]}),
        "Gradient Boosting": (GradientBoostingClassifier(random_state=SEED, n_iter_no_change=10, validation_fraction=0.1, tol=1e-4), {
            "classifier__n_estimators": randint(80, 401), "classifier__learning_rate": loguniform(0.01, 0.2),
            "classifier__max_depth": randint(1, 4), "classifier__subsample": [0.7, 0.85, 1.0],
            "classifier__min_samples_leaf": randint(1, 8)}),
    }

def _metrics(y_true, pred, score):
    return {"accuracy": round(float(accuracy_score(y_true, pred)), 4),
            "precision": round(float(precision_score(y_true, pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y_true, pred, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, score)), 4)}

def _roc_points(y_true, score, max_points=150):
    fpr, tpr, thresholds = roc_curve(y_true, score)
    if len(fpr) > max_points:
        idx = np.linspace(0, len(fpr)-1, max_points, dtype=int)
        fpr, tpr, thresholds = fpr[idx], tpr[idx], thresholds[idx]
    return {"fpr": [round(float(v), 6) for v in fpr], "tpr": [round(float(v), 6) for v in tpr],
            "thresholds": [None if not np.isfinite(v) else round(float(v), 6) for v in thresholds]}

def evaluate_models() -> dict[str, Any]:
    x, y = _load_data()
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=TEST_SIZE, random_state=SEED, stratify=y)
    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=SEED)
    results, fitted, best_params, best_cv_scores = {}, {}, {}, {}
    for name, (estimator, distributions) in _search_spaces().items():
        search = RandomizedSearchCV(_pipeline(estimator), distributions, n_iter=SEARCH_ITERATIONS,
            scoring="roc_auc", cv=cv, random_state=SEED, n_jobs=-1, refit=True, return_train_score=False)
        # Only the 80% training partition is passed into cross-validation and parameter selection.
        search.fit(x_train, y_train)
        selected = search.best_estimator_
        # Each selected model is scored once against the untouched 20% holdout.
        prediction = selected.predict(x_test)
        probability = selected.predict_proba(x_test)[:, 1]
        matrix = confusion_matrix(y_test, prediction, labels=[0, 1])
        results[name] = {"metrics": _metrics(y_test, prediction, probability),
            "confusion_matrix": {"labels": [0, 1], "matrix": matrix.astype(int).tolist()},
            "roc_curve_points": _roc_points(y_test, probability)}
        fitted[name] = selected
        best_params[name] = {k.replace("classifier__", ""): (float(v) if isinstance(v, np.floating) else int(v) if isinstance(v, np.integer) else v) for k, v in search.best_params_.items()}
        best_cv_scores[name] = round(float(search.best_score_), 4)
    return {"results": results, "models": fitted, "x_test": x_test, "y_test": y_test,
        "training_records": int(len(x)), "train_split_records": int(len(x_train)), "test_records": int(len(x_test)),
        "features": FEATURES, "best_params": best_params, "best_cv_roc_auc": best_cv_scores,
        "cv_folds": CV_FOLDS, "search_iterations": SEARCH_ITERATIONS, "scoring": "roc_auc"}

def build_serving_bundle(evaluation: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build the production prediction bundle after offline model selection."""
    ev = evaluation or evaluate_models()
    x, y = _load_data()
    primary = ev["models"]["Logistic Regression"]
    primary.fit(x, y)  # Refit selected configuration on all records after holdout evaluation.
    return {"model": primary, "model_name": "Logistic Regression",
        "metrics": ev["results"]["Logistic Regression"]["metrics"],
        "comparison": [{"model_name": n, **v} for n, v in ev["results"].items()],
        "training_records": ev["training_records"], "test_records": ev["test_records"]}

def _build_fast_fallback_bundle() -> dict[str, Any]:
    """
    Fast safety net for deployments where the offline tuned artifact is absent.
    It evaluates a simple Logistic Regression on one stratified holdout, then
    refits it on all records. Hyperparameter search remains in the offline
    evaluation/training workflow and is never run during a user's request.
    """
    x, y = _load_data()
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=TEST_SIZE, random_state=SEED, stratify=y
    )
    model = _pipeline(LogisticRegression(C=1.0, max_iter=1000, random_state=SEED))
    model.fit(x_train, y_train)
    pred = model.predict(x_test)
    probability = model.predict_proba(x_test)[:, 1]
    metrics = _metrics(y_test, pred, probability)
    model.fit(x, y)
    name = "Logistic Regression (fast fallback)"
    return {
        "model": model,
        "model_name": name,
        "metrics": metrics,
        "comparison": [{"model_name": name, "metrics": metrics}],
        "training_records": int(len(x)),
        "test_records": int(len(x_test)),
    }


@lru_cache(maxsize=1)
def _bundle():
    # Prefer the fully tuned artifact produced by the offline training workflow.
    if MODEL_BUNDLE_PATH.exists():
        return joblib.load(MODEL_BUNDLE_PATH)
    # Never run multi-model RandomizedSearchCV inside a live prediction request.
    return _build_fast_fallback_bundle()

def get_model_info():
    b = _bundle()
    return {"model_name": b["model_name"], "metrics": b["metrics"], "comparison": b["comparison"],
        "training_records": b["training_records"], "test_records": b["test_records"], "features": FEATURES, "dataset_name": "Pima Indians Diabetes Dataset",
        "evaluation": {"method": "Single stratified holdout after training-only hyperparameter search",
            "test_size": TEST_SIZE, "random_state": SEED, "cv_folds": CV_FOLDS, "scoring": "roc_auc", "positive_class": 1},
        "notes": {"en": "Educational demonstration only. Uses all eight Pima features. Zero values in Glucose, BloodPressure, SkinThickness, Insulin, and BMI are treated as missing. Missing values are median-imputed by the fitted pipeline; optional input fields may therefore be estimated from the training-data median. Not a diagnosis or individual clinical risk estimate.",
            "ar": "للتوضيح التعليمي فقط. يستخدم الخصائص الثمانية في بيانات Pima. تُعامل القيم الصفرية في الجلوكوز وضغط الدم وسُمك الجلد والإنسولين ومؤشر كتلة الجسم كقيم مفقودة. تُعوّض المدخلات الناقصة بوسيط بيانات التدريب، لذلك قد تُقدّر بعض الخصائص غير المُدخلة بهذه الطريقة. النتيجة ليست تشخيصًا أو تقديرًا طبيًا فرديًا."}}

def predict_diabetes(features: dict[str, float]):
    b = _bundle()
    sample_values = {}
    for name in FEATURES:
        value = features.get(name)
        if value is None or (name in ZERO_AS_MISSING and float(value) == 0):
            sample_values[name] = np.nan
        else:
            sample_values[name] = float(value)
    sample = pd.DataFrame([sample_values], columns=FEATURES)
    prediction = int(b["model"].predict(sample)[0])
    score = float(b["model"].predict_proba(sample)[0][1] * 100)
    info = get_model_info()
    return {"prediction": prediction, "model_score": round(score, 1), "model_name": b["model_name"],
        "metrics": info["metrics"], "comparison": info["comparison"], "training_records": b["training_records"],
        "dataset_name": "Pima Indians Diabetes Dataset", "notes": info["notes"]}

@lru_cache(maxsize=1)
def get_stability_report():
    x, y = _load_data()
    splitter = StratifiedShuffleSplit(n_splits=1000, test_size=TEST_SIZE, random_state=2026)
    values = {k: [] for k in ("accuracy", "precision", "recall", "f1", "roc_auc")}
    model = _pipeline(LogisticRegression(C=1.0, max_iter=3000, random_state=SEED))
    for train_idx, test_idx in splitter.split(x, y):
        model.fit(x.iloc[train_idx], y.iloc[train_idx])
        yt = y.iloc[test_idx]
        pred, score = model.predict(x.iloc[test_idx]), model.predict_proba(x.iloc[test_idx])[:, 1]
        for key, value in _metrics(yt, pred, score).items():
            values[key].append(value)
    summary = {}
    for key, items in values.items():
        arr = np.asarray(items, dtype=float)
        summary[key] = {"mean": round(float(arr.mean()), 4), "std": round(float(arr.std(ddof=1)), 4),
            "min": round(float(arr.min()), 4), "max": round(float(arr.max()), 4)}
    return {"runs": 1000, "training_records": int(len(x)), "test_fraction": TEST_SIZE,
        "split_method": "Repeated stratified random holdout", "random_seed": 2026, "features": FEATURES,
        "metrics": summary, "caveat": "These are 1,000 overlapping resamples of the same dataset, not independent datasets or external clinical validations."}
