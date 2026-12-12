
import os
import json
import joblib
import mlflow
import mlflow.sklearn

from pathlib import Path
from mlflow.tracking import MlflowClient


# ==========================================
# 1. MLflow Configuration
# ==========================================

TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
)

MODEL_NAME = "StudySense"
MODEL_ALIAS = "champion"

mlflow.set_tracking_uri(TRACKING_URI)

client = MlflowClient(
    tracking_uri=TRACKING_URI
)


# ==========================================
# 2. File Paths
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent

MODELS_DIR = PROJECT_ROOT / "models"

OUTPUT_PATH = MODELS_DIR / "studysense_model.joblib"
TEMP_MODEL_PATH = MODELS_DIR / "studysense_model.tmp.joblib"

METADATA_PATH = MODELS_DIR / "champion_metadata.json"
TEMP_METADATA_PATH = MODELS_DIR / "champion_metadata.tmp.json"


# ==========================================
# 3. Export Champion Model
# ==========================================

def main():

    print("\n========== STUDYSENSE MODEL EXPORT ==========")

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Get the current Champion from MLflow
    champion = client.get_model_version_by_alias(
        name=MODEL_NAME,
        alias=MODEL_ALIAS
    )

    run = client.get_run(champion.run_id)
    metrics = run.data.metrics

    print("\nChampion found!")
    print("Version:", champion.version)
    print("Run ID:", champion.run_id)

    # Validate required metrics
    required_metrics = [
        "recall",
        "f1_score"
    ]

    for metric in required_metrics:
        if metric not in metrics:
            raise ValueError(
                f"Missing required metric in MLflow: {metric}"
            )

    # Get P95 latency
    if "p95_latency_ms" in metrics:

        p95_latency = metrics["p95_latency_ms"]

    else:

        if not METADATA_PATH.exists():
            raise ValueError(
                "Champion metadata file does not exist."
            )

        # utf-8-sig supports files with or without UTF-8 BOM
        with open(
            METADATA_PATH,
            "r",
            encoding="utf-8-sig"
        ) as file:

            old_metadata = json.load(file)

        # Ensure metadata belongs to the same Champion
        if old_metadata.get("run_id") != champion.run_id:
            raise ValueError(
                "Existing latency metadata belongs to another model."
            )

        p95_latency = old_metadata["metrics"]["p95_latency_ms"]

    # Validate latency value
    if p95_latency <= 0:
        raise ValueError("Invalid P95 latency value.")

    # Load the registered Champion pipeline
    model_uri = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"

    print("\nLoading model:", model_uri)

    model = mlflow.sklearn.load_model(model_uri)

    print("Champion model loaded successfully.")

    # Prepare Champion metadata
    metadata = {
        "model_name": MODEL_NAME,
        "champion_version": champion.version,
        "run_id": champion.run_id,
        "metrics": {
            "recall": metrics["recall"],
            "f1_score": metrics["f1_score"],
            "p95_latency_ms": p95_latency
        },
        "latency_benchmark": {
            "warmup_predictions": 10,
            "measured_predictions": 200,
            "measurement_method": (
                "single-row prediction with time.perf_counter"
            )
        }
    }

    # Save model to temporary file
    joblib.dump(model, TEMP_MODEL_PATH)

    # Save metadata to temporary file
    with open(
        TEMP_METADATA_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4
        )

    # Replace existing files after successful preparation
    TEMP_MODEL_PATH.replace(OUTPUT_PATH)
    TEMP_METADATA_PATH.replace(METADATA_PATH)

    print("\n========== EXPORT SUCCESSFUL ==========")
    print("Model:", MODEL_NAME)
    print("Champion Version:", champion.version)
    print("Recall:", metrics["recall"])
    print("F1 Score:", metrics["f1_score"])
    print("P95 Latency:", p95_latency)
    print("Model saved at:", OUTPUT_PATH)
    print("Metadata saved at:", METADATA_PATH)


# ==========================================
# 4. Main
# ==========================================

if __name__ == "__main__":
    main()
