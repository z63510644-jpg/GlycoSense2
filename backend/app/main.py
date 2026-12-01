from __future__ import annotations
import os
from typing import Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from .ml_model import get_model_info, predict_diabetes

app = FastAPI(title="GlycoSense API", version="2.2.0", description="Educational health-indicator and machine-learning demonstration API. Not a diagnostic service.")
allowed_origins = [o.strip() for o in os.getenv("FRONTEND_ORIGINS", "").split(",") if o.strip()]
if allowed_origins:
    app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

class AssessmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=18, le=110)
    fasting_glucose: float = Field(ge=40, le=500)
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

class MLPredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=21, le=81)
    glucose: float = Field(ge=40, le=300)
    bmi: float = Field(ge=10, le=80)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "GlycoSense API"}

@app.get("/api/ml/metrics")
def ml_metrics():
    return get_model_info()

@app.post("/api/ml/predict")
def ml_predict(payload: MLPredictionInput):
    return predict_diabetes(age=payload.age, glucose=payload.glucose, bmi=payload.bmi)

@app.post("/api/assess", response_model=AssessmentOutput)
def assess(payload: AssessmentInput):
    """Transparent illustrative rules only; not a validated clinical model."""
    factors: list[str] = []
    points = 0
    if payload.fasting_glucose >= 126:
        points += 25
        factors.append("glucose")
    elif payload.fasting_glucose >= 100:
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
