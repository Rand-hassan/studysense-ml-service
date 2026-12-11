# StudySense – Operations Runbook

## 1. Overview
StudySense is a FastAPI service that predicts student performance risk using a trained machine learning model.

Endpoints:
- GET /health: checks API and model availability.
- POST /predict: predicts student risk.

## 2. Docker Operations
Build:
    docker build --target production -t studysense-api:v1 .

Run:
    docker run -d --name studysense-api -p 8001:8000 studysense-api:v1

Check:
    docker ps
    docker logs studysense-api
    curl http://localhost:8001/health

Stop and remove:
    docker stop studysense-api
    docker rm studysense-api

## 3. Kubernetes Operations
Start Minikube:
    minikube start --driver=docker

Load image:
    minikube image load studysense-api:v1

Apply manifests:
    kubectl apply -f k8s/deployment.yaml
    kubectl apply -f k8s/service.yaml

Check resources:
    kubectl get deployments
    kubectl get pods
    kubectl get services

Check rollout:
    kubectl rollout status deployment/studysense-api

Access API:
    kubectl port-forward service/studysense-api 8002:8000

In another terminal:
    curl http://localhost:8002/health

## 4. Troubleshooting

### Docker container is not running
    docker ps -a
    docker logs studysense-api

### Port is already in use
Use another host port, for example:
    docker run -d --name studysense-api -p 8003:8000 studysense-api:v1

### Kubernetes pod is not ready
    kubectl get pods
    kubectl describe pod POD_NAME
    kubectl logs deployment/studysense-api

### Deployment problems
    kubectl describe deployment studysense-api
    kubectl get events --sort-by=.metadata.creationTimestamp

Reapply manifests if needed:
    kubectl apply -f k8s/deployment.yaml
    kubectl apply -f k8s/service.yaml

### Health check fails
Inspect container or pod logs. Expected response:
    {"status":"ok","model_loaded":true}

## 5. Recovery
Kubernetes Deployment maintains the desired number of replicas and attempts to replace deleted or failed pods.

Check recovery:
    kubectl get pods
    kubectl rollout status deployment/studysense-api

## 6. Useful Commands
    docker images
    docker ps -a
    kubectl get all
    kubectl get endpoints studysense-api
    kubectl describe service studysense-api
