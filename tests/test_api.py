"""Tests for the StudySense API."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

AT_RISK_STUDENT = {
    "age": 18, "studytime": 1, "failures": 3, "absences": 20,
    "G1": 5, "G2": 4, "schoolsup": "no", "famsup": "no", "internet": "no",
}

STRONG_STUDENT = {
    "age": 16, "studytime": 3, "failures": 0, "absences": 2,
    "G1": 17, "G2": 18, "schoolsup": "no", "famsup": "yes", "internet": "yes",
}


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def client_without_model(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", "models/missing_model.joblib")
    with TestClient(app) as test_client:
        yield test_client


def test_health_says_ok_when_model_is_loaded(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_loaded": True}


def test_health_returns_503_when_model_is_missing(client_without_model):
    response = client_without_model.get("/health")
    assert response.status_code == 503
    assert response.json()["model_loaded"] is False


def test_predict_returns_all_fields(client):
    response = client.post("/predict", json=STRONG_STUDENT)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"risk_label", "risk_level", "high_risk_probability"}


def test_probability_is_between_0_and_1(client):
    body = client.post("/predict", json=STRONG_STUDENT).json()
    assert 0 <= body["high_risk_probability"] <= 1


def test_at_risk_student_is_flagged(client):
    body = client.post("/predict", json=AT_RISK_STUDENT).json()
    assert body["risk_label"] == 1
    assert body["risk_level"] == "High Risk"


def test_strong_student_is_not_flagged(client):
    body = client.post("/predict", json=STRONG_STUDENT).json()
    assert body["risk_label"] == 0
    assert body["risk_level"] == "Low Risk"


def test_missing_field_is_rejected(client):
    student = dict(STRONG_STUDENT)
    del student["G2"]
    assert client.post("/predict", json=student).status_code == 422


def test_grade_above_20_is_rejected(client):
    student = {**STRONG_STUDENT, "G1": 25}
    assert client.post("/predict", json=student).status_code == 422


def test_negative_absences_are_rejected(client):
    student = {**STRONG_STUDENT, "absences": -1}
    assert client.post("/predict", json=student).status_code == 422


def test_yes_no_field_rejects_other_words(client):
    student = {**STRONG_STUDENT, "internet": "maybe"}
    assert client.post("/predict", json=student).status_code == 422


def test_text_in_number_field_is_rejected(client):
    student = {**STRONG_STUDENT, "age": "sixteen"}
    assert client.post("/predict", json=student).status_code == 422


def test_unknown_field_is_rejected(client):
    student = {**STRONG_STUDENT, "favorite_color": "blue"}
    assert client.post("/predict", json=student).status_code == 422


def test_predict_returns_503_when_model_is_missing(client_without_model):
    response = client_without_model.post("/predict", json=STRONG_STUDENT)
    assert response.status_code == 503
