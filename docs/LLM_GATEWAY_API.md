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
