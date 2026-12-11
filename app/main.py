"""StudySense API: serves the champion model over HTTP."""
import os
from contextlib import asynccontextmanager

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.schemas import RiskPrediction, StudentRecord

DEFAULT_MODEL_PATH = "models/studysense_model.joblib"
FEATURE_ORDER = [
    "age", "studytime", "failures", "absences",
    "G1", "G2", "schoolsup", "famsup", "internet",
]

model_state = {"model": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = os.getenv("MODEL_PATH", DEFAULT_MODEL_PATH)
    try:
        model_state["model"] = joblib.load(model_path)
    except Exception as error:
        model_state["model"] = None
        print(f"Could not load model from {model_path}: {error}")
    yield
    model_state["model"] = None


app = FastAPI(
    title="StudySense API",
    description="Predicts whether a student is at risk of a low final math grade.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    if model_state["model"] is None:
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "model_loaded": False},
        )
    return {"status": "ok", "model_loaded": True}


@app.post("/predict", response_model=RiskPrediction)
def predict(student: StudentRecord):
    model = model_state["model"]
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    row = pd.DataFrame([student.model_dump()], columns=FEATURE_ORDER)
    label = int(model.predict(row)[0])
    probability = float(model.predict_proba(row)[0][1])

    return RiskPrediction(
        risk_label=label,
        risk_level="High Risk" if label == 1 else "Low Risk",
        high_risk_probability=round(probability, 3),
    )
