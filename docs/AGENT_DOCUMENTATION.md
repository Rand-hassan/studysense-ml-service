# StudySense AI Agent - Phase 2

## 1. Overview
This phase implements the StudySense AI Agent using Qwen2.5:3b through the LLM Gateway. The Agent uses the StudySense ML API as a prediction tool.

## 2. Architecture
1. User sends a message to the Agent.
2. Guardrails validate the input.
3. The Agent sends the message to the LLM Gateway.
4. The LLM can call `predict_student_risk`.
5. The tool sends student features to the StudySense `/predict` endpoint.
6. The prediction is returned to the LLM.
7. The Agent returns the final answer.
8. MLflow records Agent, LLM, and Tool traces.

## 3. Services
| Component | Local URL |
|---|---|
| StudySense API | http://localhost:8004 |
| LLM Gateway | http://localhost:8001 |
| AI Agent | http://localhost:8005 |

## 4. Agent Endpoints
- `GET /health` - Checks Agent health.
- `POST /chat` - Accepts a user message and returns an answer.

## 5. Prediction Tool
The `predict_student_risk` tool uses these required fields:
- age
- studytime
- failures
- absences
- G1
- G2
- schoolsup
- famsup
- internet

It calls the StudySense `/predict` endpoint and returns the prediction to the LLM.

## 6. Guardrails
Implemented in `llm/guardrails.py`:
- Rejects empty messages.
- Maximum input length: 2,000 characters.
- Detects English and Arabic prompt injection patterns.
- Blocks detected email addresses and phone numbers.
- Rejects blocked messages before calling the LLM.

## 7. MLflow Tracing
MLflow records:
- `studysense_agent_request` - Agent request.
- `llm_chat_completion` - LLM calls, token usage, and latency.
- `predict_student_risk` - Prediction tool execution.

A successful tool-calling trace contained all four expected spans and had status `OK`.

## 8. Test Results
Agent tests:
`pytest -v tests/test_agent.py`

Result: 6 passed.

Full project tests:
`pytest -v`

Result: 19 passed.

Tests cover Agent health, normal responses, prompt injection, email PII, long inputs, tool calling, and the existing StudySense API.

## 9. Running the Agent
Activate the environment:
`source .venv/bin/activate`

Start the Agent:
`uvicorn llm.agent:app --host 0.0.0.0 --port 8005`

Health check:
`curl http://localhost:8005/health`

The StudySense API and LLM Gateway must also be running for prediction tool calling.

## 10. Added Files
- `llm/agent.py`
- `llm/guardrails.py`
- `tests/test_agent.py`
- `docs/AGENT_DOCUMENTATION.md`
