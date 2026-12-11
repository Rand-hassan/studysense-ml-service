
# Stage 1: Install API dependencies
FROM python:3.12-slim AS api-deps

WORKDIR /app

COPY requirements-api.txt .

RUN pip install --no-cache-dir -r requirements-api.txt


# Stage 2: Development environment
FROM api-deps AS development

COPY requirements-dev.txt .

RUN pip install --no-cache-dir -r requirements-dev.txt

CMD ["pytest", "-q"]


# Stage 3: Production image
FROM api-deps AS production

WORKDIR /app

# Create a non-root user
RUN useradd --create-home --uid 10001 appuser

# Copy application and trained model
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser models/ ./models/

# Model location
ENV MODEL_PATH=/app/models/studysense_model.joblib

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Run as non-root user
USER appuser

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

# Start FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
