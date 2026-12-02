from __future__ import annotations
import os
from typing import Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .ml_model import get_model_info, get_stability_report, predict_diabetes

app = FastAPI(title="GlycoSense API", version="2.2.0", description="Educational health-indicator and machine-learning demonstration API. Not a diagnostic service.")
allowed_origins = [o.strip() for o in os.getenv("FRONTEND_ORIGINS", "").split(",") if o.strip()]
if allowed_origins:
    app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

class AssessmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=18, le=110)
    glucose_2h: float | None = Field(default=None, ge=40, le=300)
    bmi: float = Field(ge=10, le=80)
    systolic_bp: int = Field(ge=60, le=260)
    family_history: bool
    smoking: bool
    physical_activity: Literal["yes", "no"]

class AssessmentOutput(BaseModel):
    score: int
    band: Literal["lower", "middle", "higher"]
    factors: list[str]
    note: str
    educational_only: bool = True


class ClinicalLabInput(BaseModel):
    """Laboratory threshold interpretation for non-pregnant adults; not a diagnosis."""
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=18, le=110)
    hba1c: float | None = Field(default=None, ge=3, le=20)
    fasting_glucose: float | None = Field(default=None, ge=20, le=700)
    ogtt_2h: float | None = Field(default=None, ge=20, le=700)

    @model_validator(mode="after")
    def require_at_least_one_lab(self):
        if all(v is None for v in (self.hba1c, self.fasting_glucose, self.ogtt_2h)):
            raise ValueError("Enter at least one laboratory result.")
        return self

class MLPredictionInput(BaseModel):
    """Uses all eight features; optional measurements are imputed by the fitted pipeline."""
    model_config = ConfigDict(extra="forbid")
    age: float = Field(ge=21, le=81)
    glucose: float = Field(ge=0, le=300)
    bmi: float = Field(ge=0, le=80)
    pregnancies: float | None = Field(default=None, ge=0, le=20)
    blood_pressure: float | None = Field(default=None, ge=0, le=200)
    skin_thickness: float | None = Field(default=None, ge=0, le=100)
    insulin: float | None = Field(default=None, ge=0, le=900)
    diabetes_pedigree_function: float | None = Field(default=None, ge=0, le=3)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "GlycoSense API"}

@app.get("/api/ml/metrics")
def ml_metrics():
    return get_model_info()


@app.get("/api/ml/stability")
def ml_stability():
    """Run and cache 1,000 randomized evaluations on explicit user request."""
    return get_stability_report()


@app.post("/api/clinical/interpret")
def interpret_clinical_labs(payload: ClinicalLabInput):
    """Compare adult lab values with ADA 2026 thresholds; never diagnose."""
    definitions = [
        ("hba1c", "HbA1c", payload.hba1c, "%", 5.7, 6.5),
        ("fasting_glucose", "Fasting plasma glucose", payload.fasting_glucose, "mg/dL", 100, 126),
        ("ogtt_2h", "2-hour 75-g OGTT plasma glucose", payload.ogtt_2h, "mg/dL", 140, 200),
    ]
    tests = []
    for key, name, value, unit, prediabetes_cutoff, diabetes_cutoff in definitions:
        if value is None:
            continue
        if value >= diabetes_cutoff:
            category = "diabetes_range"
        elif value >= prediabetes_cutoff:
            category = "prediabetes_range"
        else:
            category = "below_threshold"
        reference = {
            "below_threshold": f"Below {prediabetes_cutoff} {unit}",
            "prediabetes_range": f"{prediabetes_cutoff} to below {diabetes_cutoff} {unit}",
            "diabetes_range": f"{diabetes_cutoff} or higher {unit}",
        }[category]
        tests.append({"key": key, "name": name, "value": value, "unit": unit, "category": category, "reference": reference})
    if any(t["category"] == "diabetes_range" for t in tests):
        overall = "diabetes_range_requires_confirmation"
    elif any(t["category"] == "prediabetes_range" for t in tests):
        overall = "prediabetes_range"
    else:
        overall = "below_thresholds"
    return {
        "overall": overall,
        "tests": tests,
        "educational_only": True,
        "confirmation_required": overall == "diabetes_range_requires_confirmation",
        "notes": {
            "en": "These are laboratory reference thresholds, not a diagnosis. In the absence of unequivocal hyperglycemia, abnormal results require confirmation with repeat testing. Discuss results with a qualified healthcare professional. Criteria shown are for non-pregnant adults; pregnancy and other clinical circumstances need different assessment.",
            "ar": "هذه حدود مرجعية للتحاليل وليست تشخيصًا. في غياب ارتفاع واضح وحاسم، يجب تأكيد النتائج غير الطبيعية بإعادة الفحص. ناقش النتائج مع مختص صحي مؤهل. المعايير للبالغين غير الحوامل؛ الحمل وبعض الحالات الطبية تحتاج تقييمًا مختلفًا."
        },
        "guideline": "American Diabetes Association — Standards of Care in Diabetes 2026, Section 2",
        "guideline_url": "https://doi.org/10.2337/dc26-s002",
    }

@app.post("/api/ml/predict")
def ml_predict(payload: MLPredictionInput):
    return predict_diabetes({
        "Pregnancies": payload.pregnancies,
        "Glucose": payload.glucose,
        "BloodPressure": payload.blood_pressure,
        "SkinThickness": payload.skin_thickness,
        "Insulin": payload.insulin,
        "BMI": payload.bmi,
        "DiabetesPedigreeFunction": payload.diabetes_pedigree_function,
        "Age": payload.age,
    })

@app.post("/api/assess", response_model=AssessmentOutput)
def assess(payload: AssessmentInput):
    """Transparent illustrative rules only; not a validated clinical model."""
    factors: list[str] = []
    points = 0
    if payload.glucose_2h is not None and payload.glucose_2h >= 200:
        points += 25
        factors.append("glucose")
    elif payload.glucose_2h is not None and payload.glucose_2h >= 140:
        points += 12
        factors.append("glucose")
    if payload.bmi >= 30:
        points += 15
        factors.append("bmi")
    elif payload.bmi >= 25:
        points += 7
        factors.append("bmi")
    if payload.systolic_bp >= 140:
        points += 12
        factors.append("blood_pressure")
    elif payload.systolic_bp >= 130:
        points += 5
        factors.append("blood_pressure")
    if payload.family_history:
        points += 15
        factors.append("family_history")
    if payload.physical_activity == "no":
        points += 8
        factors.append("physical_activity")
    if payload.smoking:
        points += 5
        factors.append("smoking")
    if payload.age >= 45:
        points += 5
        factors.append("age")
    score = min(points, 100)
    band = "lower" if score < 25 else "middle" if score < 50 else "higher"
    return AssessmentOutput(score=score, band=band, factors=factors, note="This is an illustrative educational ruleset, not a clinical risk probability, diagnosis, screening recommendation, or substitute for professional medical advice.")
