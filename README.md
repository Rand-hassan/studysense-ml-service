
# StudySense – Student Performance Risk Predictor

## Project Overview

StudySense is a machine learning project that predicts whether a student may be at risk of receiving a low final Mathematics grade. The goal is to help identify students who may benefit from early academic support.

The prediction is an indication of possible risk, not a definitive judgment of a student's ability.

## Dataset

- Source: [UCI Student Performance Dataset](https://archive.ics.uci.edu/dataset/320/student+performance)
- Dataset used: `student-mat.csv` (Mathematics)
- Target:
  - `High Risk (1)`: G3 < 10
  - `Low Risk (0)`: G3 >= 10
- `G3` is used to create the target and is not included as an input feature.

### Input Features

`age`, `studytime`, `failures`, `absences`, `G1`, `G2`, `schoolsup`, `famsup`, `internet`

## Repository Structure

```text
studysense-ml-service/
├── training/
│   ├── inspect_data.py
│   ├── prepare_data.py
│   ├── preprocessing.py
│   └── train.py
├── data/
│   └── raw/
│       └── student-mat.csv
├── models/
├── app/
├── dashboard/
├── tests/
├── docs/
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── .dockerignore
├── register_model.py
├── MODEL_SELECTION.md
├── requirements.txt
├── requirements-api.txt
├── requirements-dev.txt
└── README.md
```

## Environment Setup (Windows PowerShell)

Python 3.12 is recommended.

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Model Training with MLflow

Start the MLflow tracking server from the project root:

```powershell
python -m mlflow server --backend-store-uri sqlite:///studysense_mlflow.db --default-artifact-root ./mlartifacts_sqlite --host 127.0.0.1 --port 5000
```

Keep this terminal running.

Open a second PowerShell terminal, activate the virtual environment, and run:

```powershell
python training/train.py
```

Open the MLflow UI at:

http://127.0.0.1:5000

The training script compares three candidate models:

- Logistic Regression
- Decision Tree
- Random Forest

## Model Selection and Registration

The current selected model is Logistic Regression.

Selection results are documented in `MODEL_SELECTION.md`.

To register the selected model and assign the `champion` alias, run:

```powershell
python register_model.py
```

The registered model name is:

`StudySense`

The model alias is:

`champion`

The current local registry has version 2 assigned to this alias.

**Important:** The MLflow database and model artifacts are currently stored locally. Other team members cannot access this local registry through GitHub. A shared MLflow tracking server or a separately shared model artifact is required for team-wide access.

## Current Model Results

| Metric | Logistic Regression |
|---|---:|
| Accuracy | 91.1% |
| Precision | 82.8% |
| Recall | 92.3% |
| F1 Score | 87.3% |

These results are based on the current test split and should be interpreted with caution. The test set is relatively small, so the reported metrics may vary with different data splits.

## API Service

The project provides a REST API built with FastAPI.

The API provides the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Checks API and model availability |
| `/predict` | POST | Predicts student performance risk |

The API uses the trained model stored in:

`models/studysense_model.joblib`

### Run the API Locally

Install API dependencies:

```bash
pip install -r requirements-api.txt
```

Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open the interactive API documentation at:

http://localhost:8000/docs

## Docker Deployment

The project includes a multi-stage Dockerfile with separate dependency, development, and production stages.

### Build the Docker Image

Run this command from the project root:

```bash
docker build --target production -t studysense-api:v1 .
```

### Run the Container

```bash
docker run -d --name studysense-api -p 8001:8000 studysense-api:v1
```

### Check Container Status

```bash
docker ps
```

### Test the Health Endpoint

```bash
curl http://localhost:8001/health
```

Expected response:

```json
{
  "status": "ok",
  "model_loaded": true
}
```

### Test the Prediction Endpoint

```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 18,
    "studytime": 2,
    "failures": 0,
    "absences": 4,
    "G1": 12,
    "G2": 13,
    "schoolsup": "no",
    "famsup": "yes",
    "internet": "yes"
  }'
```

The API returns a risk label, risk level, and high-risk probability.

## Kubernetes Deployment

The project includes Kubernetes configuration files in the `k8s/` directory:

- `deployment.yaml`: Defines the application Deployment.
- `service.yaml`: Exposes the application through a NodePort Service.

The deployment uses one replica and includes readiness and liveness probes, as well as CPU and memory resource requests and limits.

The following instructions use Minikube.

### 1. Load the Docker Image into Minikube

```bash
minikube image load studysense-api:v1
```

### 2. Apply the Kubernetes Configurations

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

### 3. Check Deployment Status

```bash
kubectl get pods
kubectl get deployments
kubectl get services
```

Wait until the application Pod shows `1/1 Running`.

### 4. Access the API Using Port Forwarding

Start port forwarding:

```bash
kubectl port-forward service/studysense-api 8002:8000
```

Keep this terminal running.

Open another terminal and check the health endpoint:

```bash
curl http://localhost:8002/health
```

Expected response:

```json
{
  "status": "ok",
  "model_loaded": true
}
```

### 5. Test the Prediction Endpoint

```bash
curl -X POST http://localhost:8002/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 18,
    "studytime": 2,
    "failures": 0,
    "absences": 4,
    "G1": 12,
    "G2": 13,
    "schoolsup": "no",
    "famsup": "yes",
    "internet": "yes"
  }'
```

### 6. Verify Kubernetes Self-Healing

Kubernetes automatically replaces a Pod if it is deleted while its Deployment is active.

Check the current Pod:

```bash
kubectl get pods
```

Delete the current Pod using its actual name:

```bash
kubectl delete pod <pod-name>
```

Check the Pods again:

```bash
kubectl get pods
```

## 7. GitOps Deployment with Argo CD

StudySense uses Argo CD to manage Kubernetes deployments through GitOps.

The Argo CD Application configuration is stored in:

`gitops/argocd/application.yaml`

Argo CD monitors the GitHub repository and synchronizes Kubernetes manifests from the `main` branch and `k8s/` directory.

### Automated Sync and Self-Healing

The Argo CD Application enables:

- Automated synchronization.
- Automatic pruning of resources.
- Self-healing when the live cluster configuration changes.

### Verify Argo CD Application

Run:

```bash
kubectl get applications -n argocd
```

Expected result:

```text
NAME        SYNC STATUS   HEALTH STATUS
studysense  Synced        Healthy
```

### Verify Kubernetes Resources

Run:

```bash
kubectl get deployments,services,pods
```

The StudySense API should have one available replica and one running Pod.

### Verify API Health Through Kubernetes

Run:

```bash
kubectl port-forward service/studysense-api 8003:8000
```

In another terminal:

```bash
curl http://localhost:8003/health
```

Expected response:

```json
{"status":"ok","model_loaded":true}
```

### Verify Prediction Through Kubernetes

Run:

```bash
curl -X POST http://localhost:8003/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 18,
    "studytime": 2,
    "failures": 0,
    "absences": 4,
    "G1": 12,
    "G2": 13,
    "schoolsup": "no",
    "famsup": "yes",
    "internet": "yes"
  }'
```

Expected response:

```json
{"risk_label":0,"risk_level":"Low Risk","high_risk_probability":0.017}
```

### Deployment Verification Results

- Argo CD synchronization: Synced.
- Argo CD application health: Healthy.
- Kubernetes Deployment: 1/1 Available.
- Kubernetes Pod: 1/1 Running.
- API health endpoint: Successful.
- Prediction endpoint: Successful.
- Kubernetes self-healing: Verified.

A replacement Pod should be created automatically by the Deployment controller.

## Deployment Features

- Multi-stage Docker build.
- Separate production and development stages.
- Non-root user in the production container.
- Docker health check.
- Configurable model path using the `MODEL_PATH` environment variable.
- Kubernetes Deployment with one replica.
- Readiness and liveness probes.
- CPU and memory resource requests and limits.
- Kubernetes NodePort Service.
- Automatic Pod replacement through Kubernetes Deployment self-healing.

## Notes

- The trained model file must be available at `models/studysense_model.joblib` when building the Docker image.
- The Docker image must be loaded into Minikube before applying the Kubernetes Deployment when using the local Minikube environment.
- The example commands use different host ports to avoid conflicts with other local services.
- The Kubernetes port-forward command must remain running while testing the API.
- The MLflow tracking database and artifacts are local unless a shared tracking server or shared artifact storage is configured.

