"""Shapes of the data that goes into and comes out of the StudySense API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StudentRecord(BaseModel):
    """One student's details, sent to /predict."""

    model_config = ConfigDict(extra="forbid")

    age: int = Field(ge=15, le=22, description="Student age in years")
    studytime: int = Field(ge=1, le=4, description="Weekly study time level (1 to 4)")
    failures: int = Field(ge=0, le=4, description="Number of past class failures")
    absences: int = Field(ge=0, le=93, description="Number of school absences")
    G1: int = Field(ge=0, le=20, description="First period grade (0 to 20)")
    G2: int = Field(ge=0, le=20, description="Second period grade (0 to 20)")
    schoolsup: Literal["yes", "no"] = Field(description="Extra school support")
    famsup: Literal["yes", "no"] = Field(description="Family educational support")
    internet: Literal["yes", "no"] = Field(description="Internet access at home")


class RiskPrediction(BaseModel):
    """What /predict sends back."""

    risk_label: int
    risk_level: Literal["High Risk", "Low Risk"]
    high_risk_probability: float
