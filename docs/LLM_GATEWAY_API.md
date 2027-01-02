# StudySense LLM Gateway API

## Service
- Name: studysense-llm-gateway
- Model: qwen2.5:3b
- Backend: Ollama
- Protocol: OpenAI-compatible API

## Kubernetes
- Internal Base URL: http://studysense-llm-gateway:8001/v1
- Service Port: 8001
- NodePort: 30081

## Endpoints

### Health Check
GET /health

Response:
{"status": "ok"}

### Chat Completions
POST /v1/chat/completions

Request:
{
  "model": "qwen2.5:3b",
  "messages": [
    {
      "role": "user",
      "content": "Your prompt here"
    }
  ],
  "stream": false
}

Response:
OpenAI-compatible chat completion response.

## Metrics
GET /metrics

Exposes:
- llm_requests_total
- llm_errors_total
- llm_request_latency_seconds

## Integration Notes
- Use stream=false.
- The Gateway forwards requests to Ollama.
- The Agent should use the internal Kubernetes service URL when running inside the cluster.
- For local testing, use http://localhost:8002/v1 while port-forwarding is active.

## Why Ollama?
Ollama was selected as the LLM inference runtime for StudySense for the following reasons:
- **Local Model Hosting:** Runs Qwen 2.5 3B locally without depending on an external inference API.
- **Cost Control:** Avoids third-party per-request inference API charges, while using local hardware resources.
- **GPU Acceleration:** Supports GPU-based inference, allowing the project to benefit from the NVIDIA RTX 5050 GPU.
- **API Compatibility:** Provides an OpenAI-compatible API that simplifies integration with the StudySense LLM Gateway.
- **Deployment Control:** Allows the project team to manage the model runtime and inference configuration.

Ollama serves the Qwen 2.5 3B model on port 11434, while the StudySense LLM Gateway exposes the API on port 8001.

## Monitoring
Prometheus collects metrics from the LLM Gateway every 15 seconds.
Grafana provides a dashboard for monitoring requests, errors, token usage, and latency.

Additional token metrics:
- llm_prompt_tokens_total
- llm_completion_tokens_total
- llm_tokens_total

The llm_request_latency_seconds metric represents cumulative request latency, not average latency.
