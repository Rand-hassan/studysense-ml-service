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

## 7. Rollback
Use rollback when a new version does not work and we need to go back to a working one.

Check the revisions of the Deployment:
    kubectl rollout history deployment/studysense-api

Option A: undo the last change
    kubectl rollout undo deployment/studysense-api
    kubectl rollout status deployment/studysense-api --timeout=120s

Option B: go to a specific older image
Every successful CI run on main pushes an image tagged sha-<full commit hash>. Find the full hash with:
    git log --format='%H %s' | head
Check that the image exists:
    docker manifest inspect ghcr.io/rand-hassan/studysense-api:sha-<full-hash>
Then switch to it:
    kubectl set image deployment/studysense-api studysense-api=ghcr.io/rand-hassan/studysense-api:sha-<full-hash>
    kubectl rollout status deployment/studysense-api --timeout=120s

If the image tag does not exist, the new pod never becomes Ready. Kubernetes keeps the old pod running, so the service stays up. Run Option A to go back.

Note: the manifest uses the latest tag, so "kubectl rollout undo" only changes something after the image was changed with "kubectl set image".

GitOps way: revert the bad commit in Git and push to main.
    git revert <bad-commit-hash>
    git push origin main
If Argo CD is installed on the cluster, it applies the reverted manifests by itself. If not, run:
    kubectl apply -f k8s/

After a rollback, restart any port-forward, because the pod was replaced:
    kubectl port-forward service/studysense-api 8002:8000
