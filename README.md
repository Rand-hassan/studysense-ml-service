# StudySense – Student Risk Prediction API

## Quick Start

**Run the entire API with one command:**

```bash
docker compose up --build
```

Once the service starts, open:

- API: http://localhost:8000
- Interactive API Documentation: http://localhost:8000/docs

To stop the service:

```bash
docker compose down
```

## Overview

StudySense is a machine learning service that predicts whether a student is at risk of receiving a low final mathematics grade.

The project uses the **UCI Student Performance dataset** and a trained classification model served through a REST API built with FastAPI.

## Features

- Predicts student academic risk using nine input features.
- Provides a risk label, risk level, and high-risk probability.
- Validates incoming student data.
- Tracks model experiments and promotion decisions using MLflow.
- Supports Docker and Kubernetes deployment.
- Uses GitHub Actions for automated testing, security scanning, and Docker image publishing.

## Tech Stack

- Python 3.12
- FastAPI
- Scikit-learn
- MLflow
- Docker and Docker Compose
- Kubernetes and Argo CD manifests
- GitHub Actions
- Pytest

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API and model availability |
| POST | `/predict` | Predicts student academic risk |

### Example Prediction Input

```json
{
  "age": 18,
  "studytime": 2,
  "failures": 0,
  "absences": 4,
  "G1": 12,
  "G2": 13,
  "schoolsup": "no",
  "famsup": "yes",
  "internet": "yes"
}
```

### Example Response

```json
{
  "risk_label": 0,
  "risk_level": "Low Risk",
  "high_risk_probability": 0.017
}
```

## Testing

Run the test suite:

```bash
pytest -v
```

The project includes automated API tests covering prediction responses, input validation, and model availability.

GitHub Actions runs automated tests and a Trivy security scan before building and publishing the Docker image.

## Model Management

MLflow tracks training experiments, compares candidate models, and manages model promotion.

A promotion gate evaluates candidate models against the current champion using performance metrics and latency requirements.

## Deployment

The repository includes Kubernetes deployment and service manifests, along with an Argo CD application configuration for GitOps-based deployment.

See `RUNBOOK.md` for deployment, troubleshooting, and rollback instructions.

## Project Documentation

- `RUNBOOK.md` – Operational instructions and troubleshooting.
- `COST.md` – Deployment cost estimation.
- `docs/architecture.md` – System architecture diagram.
- `k8s/` – Kubernetes manifests.
- `gitops/argocd/` – Argo CD application configuration.

## Dataset

**Source:** UCI Machine Learning Repository – Student Performance Dataset.

The target variable represents student risk:

- `1`: At risk (final grade below 10).
- `0`: Not at risk (final grade of 10 or above).

---

**StudySense – Machine Learning for Student Academic Risk Prediction**