import json
import math
import os
from pathlib import Path

import mlflow
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException


# ==========================================
# 1. Configuration
# ==========================================

TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
)

MODEL_NAME = "StudySense"
EXPERIMENT_NAME = "StudySense"

CHAMPION_METADATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "champion_metadata.json"
)

MAX_P95_LATENCY = 50.0
CHALLENGER_RUN_NAME = "Logistic Regression"

mlflow.set_tracking_uri(TRACKING_URI)
client = MlflowClient()


# ==========================================
# 2. Helper Functions
# ==========================================

def validate_metric(value, metric_name, min_value, max_value=None):
    """Validate that a metric exists and has a valid numeric value."""

    if value is None:
        raise ValueError(f"Missing metric: {metric_name}")

    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid numeric value for {metric_name}.")

    if not math.isfinite(value):
        raise ValueError(f"Invalid {metric_name}: value is not finite.")

    if value < min_value:
        raise ValueError(f"Invalid {metric_name}: value is too small.")

    if max_value is not None and value > max_value:
        raise ValueError(f"Invalid {metric_name}: value is too large.")

    return value


def get_run_metrics(run, required_metrics):
    """Read and validate required metrics from an MLflow run."""

    result = {}

    for metric in required_metrics:
        value = run.data.metrics.get(metric)

        if value is None:
            raise ValueError(f"Missing required metric: {metric}")

        result[metric] = value

    return result


def load_champion_metadata():
    """Load the currently approved champion from the project repository."""

    if not CHAMPION_METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Champion metadata not found: {CHAMPION_METADATA_PATH}"
        )

    with open(CHAMPION_METADATA_PATH, "r", encoding="utf-8-sig") as file:
        metadata = json.load(file)

    if metadata.get("model_name") != MODEL_NAME:
        raise ValueError("Champion metadata contains an unexpected model name.")

    metrics = metadata.get("metrics", {})

    recall = validate_metric(
        metrics.get("recall"), "Champion Recall", 0.0, 1.0
    )

    f1 = validate_metric(
        metrics.get("f1_score"), "Champion F1 Score", 0.0, 1.0
    )

    latency = validate_metric(
        metrics.get("p95_latency_ms"), "Champion P95 Latency", 0.0
    )

    return metadata, recall, f1, latency


def get_experiment():
    """Get the MLflow experiment."""

    experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

    if experiment is None:
        raise ValueError(
            f"Experiment '{EXPERIMENT_NAME}' was not found."
        )

    return experiment


def get_challenger_run(experiment):
    """Get the latest completed challenger run."""

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string=(
            f"tags.mlflow.runName = '{CHALLENGER_RUN_NAME}'"
        ),
        order_by=["attributes.start_time DESC"],
        max_results=100
    )

    finished_runs = [
        run for run in runs
        if run.info.status == "FINISHED"
    ]

    if not finished_runs:
        raise ValueError("No finished challenger run found.")

    return finished_runs[0]


def get_challenger_model(experiment, run_id):
    """Find the logged model belonging to the challenger run."""

    logged_models = client.search_logged_models(
        experiment_ids=[experiment.experiment_id],
        filter_string=f"source_run_id = '{run_id}'"
    )

    if not logged_models:
        raise ValueError(
            "No logged model artifact found for the challenger."
        )

    challenger_model = max(
        logged_models,
        key=lambda model: getattr(model, "creation_timestamp", 0) or 0
    )

    if not challenger_model.model_uri:
        raise ValueError("Challenger model URI is missing.")

    return challenger_model.model_uri


def write_github_output(accepted):
    """Expose the gate result to later GitHub Actions steps."""

    output_path = os.getenv("GITHUB_OUTPUT")

    if output_path:
        with open(output_path, "a", encoding="utf-8") as file:
            file.write(f"accepted={'true' if accepted else 'false'}\n")


# ==========================================
# 3. Main Promotion Logic
# ==========================================

def main():

    print("\n========== STUDYSENSE PROMOTION GATE ==========")

    # Load the approved champion from the repository.
    metadata, champion_recall, champion_f1, champion_latency = (
        load_champion_metadata()
    )

    print("\n========== CURRENT CHAMPION ==========")
    print("Version:", metadata.get("champion_version"))
    print("Run ID:", metadata.get("run_id"))
    print("Recall:", champion_recall)
    print("F1 Score:", champion_f1)
    print("P95 Latency:", champion_latency, "ms")

    # Get the MLflow experiment.
    experiment = get_experiment()

    # Get the latest completed challenger.
    challenger = get_challenger_run(experiment)
    challenger_run_id = challenger.info.run_id

    challenger_metrics = get_run_metrics(
        challenger,
        ["recall", "f1_score", "p95_latency_ms"]
    )

    challenger_recall = validate_metric(
        challenger_metrics["recall"], "Recall", 0.0, 1.0
    )

    challenger_f1 = validate_metric(
        challenger_metrics["f1_score"], "F1 Score", 0.0, 1.0
    )

    challenger_latency = validate_metric(
        challenger_metrics["p95_latency_ms"], "P95 Latency", 0.0
    )

    print("\n========== CHALLENGER ==========")
    print("Model:", CHALLENGER_RUN_NAME)
    print("Run ID:", challenger_run_id)
    print("Recall:", challenger_recall)
    print("F1 Score:", challenger_f1)
    print("P95 Latency:", challenger_latency, "ms")

    # Validate challenger artifact.
    model_uri = get_challenger_model(
        experiment,
        challenger_run_id
    )

    print("\nChallenger model URI:", model_uri)

    # Promotion conditions.
    recall_passed = challenger_recall > champion_recall
    f1_passed = challenger_f1 >= champion_f1
    latency_passed = challenger_latency <= MAX_P95_LATENCY

    print("\n========== PROMOTION GATE ==========")
    print("Recall improved:", recall_passed)
    print("F1 did not decrease:", f1_passed)
    print("Latency within budget:", latency_passed)

    # Reject if any condition fails.
    if not all([
        recall_passed,
        f1_passed,
        latency_passed
    ]):

        print("\nPROMOTION REJECTED!")

        if not recall_passed:
            print("- Recall did not improve.")

        if not f1_passed:
            print("- F1 Score decreased.")

        if not latency_passed:
            print(
                f"- P95 latency exceeded {MAX_P95_LATENCY} ms."
            )

        print("The current champion remains unchanged.")

        write_github_output(False)
        return

    # Promote only after all conditions pass.
    print("\nAll conditions passed. Promoting model...")

    try:
        registered_model = mlflow.register_model(
            model_uri=model_uri,
            name=MODEL_NAME
        )

        client.set_registered_model_alias(
            name=MODEL_NAME,
            alias="champion",
            version=registered_model.version
        )

        print("\nPROMOTION SUCCESSFUL!")
        print("New Champion Version:", registered_model.version)

        write_github_output(True)

    except Exception as error:
        print("\nPROMOTION FAILED!")
        print("Error:", error)
        raise


# ==========================================
# 4. Entry Point
# ==========================================

if __name__ == "__main__":
    main()