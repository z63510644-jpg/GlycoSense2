"""Transparent educational scoring rules for the GlycoSense demo.

This is not a clinically validated model and must never be used for diagnosis.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Assessment:
    score: int
    band: str
    factors: tuple[str, ...]


def assess(data: dict) -> Assessment:
    points = 0
    factors: list[str] = []

    glucose = float(data["fasting_glucose"])
    bmi = float(data["bmi"])
    systolic_bp = int(data["systolic_bp"])
    age = int(data["age"])

    if glucose >= 126:
        points += 25
        factors.append("glucose")
    elif glucose >= 100:
        points += 12
        factors.append("glucose")

    if bmi >= 30:
        points += 15
        factors.append("bmi")
    elif bmi >= 25:
        points += 7
        factors.append("bmi")

    if systolic_bp >= 140:
        points += 12
        factors.append("blood_pressure")
    elif systolic_bp >= 130:
        points += 5
        factors.append("blood_pressure")

    if data["family_history"]:
        points += 15
        factors.append("family_history")
    if data["physical_activity"] == "no":
        points += 8
        factors.append("physical_activity")
    if data["smoking"]:
        points += 5
        factors.append("smoking")
    if age >= 45:
        points += 5
        factors.append("age")

    score = min(points, 100)
    if score < 25:
        band = "lower"
    elif score < 50:
        band = "moderate"
    elif score < 75:
        band = "high"
    else:
        band = "very_high"

    return Assessment(score=score, band=band, factors=tuple(factors))
