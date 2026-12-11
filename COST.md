# StudySense – Cost Analysis

## 1. Overview

StudySense is developed and tested locally using Docker and Minikube.

The project does not require a paid cloud hosting service for its current deployment.

## 2. Infrastructure and Tools

| Component | Usage | Estimated Cost |
|---|---|---|
| Python | API and machine learning development | Free |
| FastAPI | API framework | Free |
| Docker | Containerization | Free for this project setup |
| Kubernetes (Minikube) | Local orchestration | Free |
| GitHub | Source code hosting | Free within the applicable plan limits |
| GitHub Actions | CI workflow execution | Depends on plan and usage limits |
| GitHub Container Registry | Docker image storage | Depends on storage and bandwidth limits |
| MLflow | Experiment tracking | Free when self-hosted locally |

## 3. Resource Allocation

The Kubernetes Deployment defines the following resources per API container:

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 100m | 500m |
| Memory | 128Mi | 512Mi |

The deployment currently uses one replica.

## 4. Cost Optimization

The project reduces infrastructure costs by:

- Running Kubernetes locally with Minikube.
- Using a lightweight Python base image.
- Installing only API dependencies in the production image.
- Using a single replica for the current demonstration.
- Running automated tests before building and publishing the Docker image.
- Using local MLflow tracking during development.

## 5. Production Considerations

A production deployment on a cloud provider may introduce costs for:

- Compute instances or Kubernetes nodes.
- Container image storage and data transfer.
- Persistent storage for MLflow and model artifacts.
- Monitoring, logging, and backups.

Actual production costs depend on the selected cloud provider, region, instance size, storage, and usage.

## 6. Conclusion

The current StudySense development and demonstration environment can be operated without a dedicated paid cloud server. Cloud deployment costs are not included because the project currently uses local Docker and Minikube.
