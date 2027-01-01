
# StudySense – System Architecture

## 1. Overview

StudySense predicts student performance risk using a FastAPI application and a trained Logistic Regression model.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[User] --> B[Kubernetes Service]
    B --> C[StudySense API Pod]
    C --> D[FastAPI]
    D --> E[Input Validation]
    E --> F[Logistic Regression Model]
    F --> G[Risk Prediction]
    G --> H[JSON Response]
    H --> A

    I[GitHub Repository] --> J[GitHub Actions]
    J --> K[API Tests]
    J --> L[Trivy Security Scan]
    K --> M[Docker Build and Push]
    L --> M
    M --> N[GitHub Container Registry]
    N -.-> O[Docker Image]
    O --> P[Kubernetes Deployment]
    P --> C
```

## 3. Prediction Flow

1. The user sends student information to `POST /predict`.
2. FastAPI receives and validates the input.
3. The Logistic Regression model processes the input.
4. The API returns the risk label, risk level, and high-risk probability in JSON format.

## 4. Health Monitoring

The `GET /health` endpoint checks API and model availability.

Kubernetes uses:
- Readiness Probe to check whether the container can receive traffic.
- Liveness Probe to check whether the container is healthy.

## 5. Deployment

- Docker packages the API and trained model.
- Kubernetes Deployment manages the API Pod.
- Kubernetes Service exposes the API.
- CPU and memory requests and limits control resource allocation.
- Kubernetes recreates a Pod if it is deleted or fails.

## 6. CI/CD Workflow

GitHub Actions runs on pushes and pull requests targeting `main`:

1. Install dependencies.
2. Run API tests.
3. Scan for vulnerabilities using Trivy.
4. Build the production Docker image.
5. Push the image to GitHub Container Registry on pushes only.

The Docker build job runs only after tests and security scanning succeed.

## 7. Model Development

MLflow is used for experiment tracking and model registration.

The Model Promotion Gate evaluates challenger models before promoting them to the champion alias.

The deployed model is stored at `models/studysense_model.joblib`.

## 8. LLM Agent Extension

```mermaid
flowchart TD
    U[User] --> A[Agent: POST /chat]
    A --> G[Guardrails]
    G --> W[LLM Gateway]
    W --> O[Ollama: qwen2.5:3b]
    A --> P[StudySense API: POST /predict]
    A -.-> M[MLflow Tracing]
    PR[Pull Request] --> Q[Answer Gate in CI]
    Q -.tests.-> A
```

- The agent checks the input with guardrails first.
- The LLM can call /predict as a tool.
- The answer gate asks 12 questions on every pull request.
- The gateway has Kubernetes files; the agent currently runs locally.
