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

The current StudySense development and demonstration environment can be operated without a dedicated paid cloud server. A cloud cost estimate is given in section 7.

## 7. Estimated Monthly Cloud Cost

This section estimates the monthly cost if StudySense ran in the cloud instead of on a local Minikube. It is an estimate for planning. Prices checked on 12 December 2026 (USD, East US). Prices change, so check the Azure pricing calculator before any real deployment.

### 7.1 Assumptions

- The API runs 30 days a month (2,592,000 seconds).
- Each API replica uses 0.5 vCPU and 1 GiB of memory. This is the nearest Azure Container Apps size to our Kubernetes limits (500m CPU, 512Mi memory).
- Traffic is low, as in a course project. A replica is busy handling requests about 5% of the time.
- The monthly free grant of Azure Container Apps is counted only against busy time. Idle time is charged in full, so the estimate is on the safe side.
- Prices used: busy vCPU $0.000024 per second, idle vCPU $0.000003 per second, memory $0.000003 per GiB-second. Free grant per month and subscription: 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests.

### 7.2 Options

| Option | Replicas | Estimated cost per month |
|---|---:|---:|
| Azure Container Apps, scale to zero | 0 to 1 | $0 (inside the free grant; the first request after idle time is slower) |
| Azure Container Apps, 1 replica always on | 1 | about $10.39 (CPU $3.69 + memory $6.70) |
| Azure Container Apps, 2 replicas always on | 2 | about $21.86 (CPU $7.39 + memory $14.47) |
| One Azure VM (B2als v2, Linux) running the container | 1 | about $27.45 (VM only; disk and public IP are extra) |

A Kubernetes cluster on AKS in the Free tier has no control plane fee, so one B2als v2 node costs about the same as the VM option. The Free tier has no uptime SLA.

### 7.3 Other costs

| Item | Cost |
|---|---|
| GitHub Actions (standard runners, public repository) | $0 |
| GitHub Container Registry (image storage and traffic) | $0 today (GitHub says it is currently free and will announce changes one month ahead) |
| MLflow (self-hosted on a laptop) | $0 |
| Local Minikube demo (current setup) | $0 |

### 7.4 Recommendation

For a small production setup, we recommend Azure Container Apps with 2 replicas always on, at about $22 per month. Two replicas keep the service available while one pod restarts. For a demo or low traffic, 1 replica at about $10 per month is enough.

### 7.5 Sources

- Azure Container Apps prices: https://azure.microsoft.com/en-au/pricing/details/container-apps/
- Azure Container Apps billing and free grant: https://learn.microsoft.com/en-us/azure/container-apps/billing
- AKS pricing tiers: https://azure.microsoft.com/pricing/details/aks-ee/
- Azure B2als v2 VM price: https://www.economize.cloud/resources/azure/pricing/virtual-machine/b2alsv2/
- GitHub Actions billing: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- GitHub Packages billing: https://docs.github.com/en/billing/concepts/product-billing/github-packages
