# StudySense – Integrated Cost Analysis

## 1. Overview

StudySense is one integrated student-risk prediction and AI-assistant system. It combines the original machine-learning service with the LLM-powered agent added later.

The project was developed and demonstrated locally using Docker, Minikube, Ollama, and MLflow. The two development phases are therefore treated as components of one final system, not as two separately hosted projects.

This report separates:
- **Current local setup:** the integrated system runs on local hardware and does not require a dedicated paid cloud server.
- **Optional cloud deployment:** estimates for hosting the API and, separately, the LLM runtime. These are planning estimates, not an actual Azure bill.

## 2. Integrated System Components

| Component | Role in the integrated StudySense system | Cost in the current local setup |
| --- | --- | --- |
| Python | Application and machine-learning development | Free |
| FastAPI | Hosts the prediction API and agent endpoints | Free |
| Machine-learning model | Predicts student risk using the project dataset | No separate software fee |
| Docker | Builds and runs application containers | Free for this project setup |
| Kubernetes (Minikube) | Runs and orchestrates the local API deployment | Free |
| Ollama | Runs the local LLM runtime | Free |
| Qwen 2.5 3B | Language model used by the agent | Free model weights; local hardware is required |
| LLM Gateway | Provides the interface to the local LLM | Free |
| AI Agent and tool calling | Connects user requests to the StudySense prediction API | No separate software fee |
| Guardrails | Checks unsafe, empty, or overly long inputs and protects against prompt injection | No separate software fee |
| MLflow | Tracks agent traces and experiments locally | Free when self-hosted locally |
| GitHub | Source-code hosting | Free within applicable plan limits |
| GitHub Actions | Automated tests and evaluation workflow | Depends on plan and usage limits |
| GitHub Container Registry | Stores container images | Depends on storage and bandwidth limits |

## 3. Local Deployment and Resource Allocation

The current demonstration uses local hardware. The API is deployed through Minikube, while the LLM is served locally through Ollama. The agent communicates with the prediction API and the LLM Gateway.

The Kubernetes API Deployment defines the following resources per API container:

| Resource | Request | Limit |
| --- | ---: | ---: |
| CPU | 100m | 500m |
| Memory | 128Mi | 512Mi |

The current API demonstration uses one replica. The LLM runtime has its own local CPU and memory requirements; it is not included in the Kubernetes API container limits above. The exact host resources used by Ollama depend on the selected model, runtime configuration, and request load.

## 4. Cost Optimization

The integrated project reduces direct infrastructure costs by:

- Running Kubernetes locally with Minikube instead of paying for a managed cluster.
- Running Qwen through Ollama on local hardware instead of renting a dedicated cloud LLM server.
- Using a lightweight Python base image and installing only production API dependencies in the production image.
- Using one API replica for the current demonstration.
- Running automated tests and the answer-evaluation gate in CI.
- Keeping MLflow tracking local during development.
- Reusing the existing StudySense prediction API as an agent tool instead of deploying a second prediction service.

## 5. Production Considerations

A production deployment of the complete StudySense system may introduce costs for:

- Compute instances or Kubernetes nodes hosting the prediction API.
- A separate CPU or GPU-capable compute instance hosting Ollama and the selected LLM.
- Container image storage and data transfer.
- Persistent storage for MLflow data, model artifacts, and application data.
- Monitoring, logging, backups, and network traffic.

The LLM runtime is an important additional cost consideration. Hosting only the API does not represent the full cost of a cloud-hosted deployment if Ollama is also moved to the cloud.

Actual costs depend on the cloud provider, region, instance size, whether the LLM uses CPU or GPU, uptime, traffic, storage, and scaling configuration.

## 6. Current Integrated Local Cost

| Component | Estimated additional cloud-hosting cost |
| --- | ---: |
| StudySense API on local Minikube | $0 |
| Ollama and Qwen 2.5 3B on local hardware | $0 |
| AI Agent, LLM Gateway, and guardrails running locally | $0 |
| MLflow self-hosted locally | $0 |
| Local Docker and Minikube demonstration | $0 |

**Estimated additional cloud-hosting cost for the current local demonstration: $0 per month.**

This does not mean that operating the computer has no cost. Electricity, internet access, and the purchase or depreciation of local hardware are not included.

## 7. Estimated Monthly Cloud Cost for the Integrated System

This section provides an illustrative estimate for moving the integrated system to the cloud. It separates the prediction API from the LLM runtime because they have different resource requirements.

The API estimates below use the Azure Container Apps assumptions in Section 7.1. The LLM estimate uses an assumed general-purpose CPU instance rate of $0.216 per hour for a 2-vCPU, 4-GiB environment. This is a planning assumption, not a verified quote for a specific Azure service or region. It does not represent GPU hosting.

### 7.1 Assumptions

- A month is estimated as 730 hours (approximately 30.4 days).
- The API runs in Azure Container Apps with 0.5 vCPU and 1 GiB memory per replica.
- API traffic is low, and a replica is busy handling requests about 5% of the time.
- The Azure Container Apps free grant is counted against busy time only; idle time is charged in full in this conservative estimate.
- API prices used: busy vCPU $0.000024 per second, idle vCPU $0.000003 per second, and memory $0.000003 per GiB-second.
- The monthly Azure Container Apps free grant assumed is 180,000 vCPU-seconds, 360,000 GiB-seconds, and 2 million requests per subscription.
- The LLM cloud scenario assumes one CPU instance with 2 vCPUs and 4 GiB memory, running for all 730 hours at an assumed rate of $0.216 per hour.
- The LLM scenario assumes the Qwen 2.5 3B model runs on CPU. A GPU instance would have a different and generally higher cost.
- Storage, data transfer, public IP, persistent disks, taxes, and additional monitoring charges are excluded unless stated.

### 7.2 API Hosting Options

| API hosting option | Replicas | Estimated monthly API cost |
| --- | ---: | ---: |
| Azure Container Apps, scale to zero | 0 to 1 | $0 (within the assumed free grant; the first request after idle time may be slower) |
| Azure Container Apps, 1 replica always on | 1 | About $10.39 |
| Azure Container Apps, 2 replicas always on | 2 | About $21.86 |
| One Azure VM (B2als v2, Linux) running the API container | 1 | About $27.45 (VM only; disk and public IP are extra) |

These figures estimate the API component only. They do not include hosting Ollama or the LLM.

### 7.3 LLM Runtime Hosting Option

| LLM hosting option | Assumption | Estimated monthly cost |
| --- | --- | ---: |
| Ollama and Qwen 2.5 3B on an existing local computer | Uses existing local hardware | $0 additional cloud-hosting cost |
| CPU cloud instance for Ollama | Assumed 2 vCPU / 4 GiB at $0.216/hour, running 730 hours | About $157.68 |
| GPU cloud instance for Ollama | Depends on GPU type, provider, and uptime | Not estimated |

The $157.68 figure is calculated as 730 hours × $0.216/hour. It is an illustrative compute estimate only and should be replaced with a quote from the selected provider and region before deployment.

### 7.4 Combined Cloud Scenarios

The following totals combine the API estimates with the illustrative CPU-hosted LLM estimate. They assume the API and LLM run continuously and are hosted separately.

| Integrated cloud scenario | API estimate | LLM estimate | Combined estimate per month |
| --- | ---: | ---: | ---: |
| 1 API replica + CPU-hosted Ollama | $10.39 | $157.68 | About $168.07 |
| 2 API replicas + CPU-hosted Ollama | $21.86 | $157.68 | About $179.54 |
| 1 API replica + Ollama on existing local hardware | $10.39 | $0 additional cloud-hosting cost | About $10.39 |
| 2 API replicas + Ollama on existing local hardware | $21.86 | $0 additional cloud-hosting cost | About $21.86 |

The last two scenarios are hybrid deployments: the API is hosted in the cloud while Ollama remains on local hardware. They are not fully cloud-hosted and require the local LLM machine to remain reachable and available.

### 7.5 Other Costs

| Item | Estimated cost |
| --- | --- |
| GitHub Actions | $0 for standard runners in a public repository, subject to GitHub's current policy and limits |
| GitHub Container Registry | Depends on current GitHub storage and bandwidth policy |
| MLflow self-hosted locally | $0 additional cloud-hosting cost |
| Local Minikube demonstration | $0 additional cloud-hosting cost |
| Persistent cloud storage, backups, and data transfer | Not included; depends on deployment |

### 7.6 Recommendation

For the current course demonstration, keeping the complete system local is the lowest-cost option: Minikube hosts the StudySense API, and Ollama runs Qwen 2.5 3B on the local computer.

If the complete system is moved to the cloud, the LLM runtime must be included in the budget. Under the illustrative assumptions in this report, one always-on API replica plus a separate CPU instance for Ollama would cost about $168.07 per month before excluded charges. Two API replicas plus the same LLM instance would cost about $179.54 per month.

These figures are planning estimates only. The selected provider, region, instance availability, and actual resource usage must be checked before deployment.

## 8. Conclusion

StudySense is one integrated system that combines the machine-learning prediction service with an LLM-powered agent. The current local demonstration can run without a dedicated paid cloud server because the API, Ollama, agent, and MLflow are hosted locally.

For a cloud deployment, the API and LLM runtime should be budgeted as separate components and then combined to estimate the cost of the complete system. Hosting only the API would understate the cost of a fully cloud-hosted StudySense deployment.

## 9. Sources

- Azure Container Apps pricing: https://azure.microsoft.com/en-au/pricing/details/container-apps/
- Azure Container Apps billing and free grant: https://learn.microsoft.com/en-us/azure/container-apps/billing
- Azure Kubernetes Service pricing: https://azure.microsoft.com/pricing/details/aks-ee/
- Azure B2als v2 VM pricing reference: https://www.economize.cloud/resources/azure/pricing/virtual-machine/b2alsv2/
- GitHub Actions billing: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- GitHub Packages billing: https://docs.github.com/en/billing/concepts/product-billing/github-packages
- Ollama: https://ollama.com/
