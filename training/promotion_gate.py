
import math
import mlflow

from mlflow import MlflowClient
from mlflow.exceptions import MlflowException


# ==========================================
# 1. MLflow Configuration
# ==========================================

TRACKING_URI = "http://127.0.0.1:5000"

MODEL_NAME = "StudySense"
EXPERIMENT_NAME = "StudySense"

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
    """Find the latest logged model belonging to the challenger run."""

    logged_models = client.search_logged_models(
        experiment_ids=[experiment.experiment_id],
        filter_string=f"source_run_id = '{run_id}'"
    )

    if not logged_models:
        raise ValueError(
            "No logged model artifact found for the challenger."
        )

    # Select the newest artifact if multiple models exist.
    challenger_model = max(
        logged_models,
        key=lambda model: getattr(model, "creation_timestamp", 0) or 0
    )

    if not challenger_model.model_uri:
        raise ValueError("Challenger model URI is missing.")

    return challenger_model.model_uri


def get_champion():
    """Get and validate the current champion."""

    try:
        champion_version = client.get_model_version_by_alias(
            name=MODEL_NAME,
            alias="champion"
        )

    except MlflowException as error:
        raise ValueError(
            "Could not find the current champion model."
        ) from error

    champion_run = client.get_run(champion_version.run_id)

    if champion_run.info.status != "FINISHED":
        raise ValueError("Champion run is not finished.")

    metrics = get_run_metrics(
        champion_run,
        ["recall", "f1_score"]
    )

    recall = validate_metric(
        metrics["recall"], "Champion Recall", 0.0, 1.0
    )

    f1 = validate_metric(
        metrics["f1_score"], "Champion F1 Score", 0.0, 1.0
    )

    return champion_version, recall, f1


# ==========================================
# 3. Main Promotion Logic
# ==========================================

def main():

    print("\n========== STUDYSENSE PROMOTION GATE ==========")

    # Get experiment
    experiment = get_experiment()

    # Get challenger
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

    # Validate challenger artifact
    model_uri = get_challenger_model(
        experiment,
        challenger_run_id
    )

    print("\nChallenger model URI:", model_uri)

    # Get current champion
    champion_version, champion_recall, champion_f1 = get_champion()

    print("\n========== CURRENT CHAMPION ==========")
    print("Version:", champion_version.version)
    print("Run ID:", champion_version.run_id)
    print("Recall:", champion_recall)
    print("F1 Score:", champion_f1)

    # Promotion conditions
    recall_passed = challenger_recall > champion_recall
    f1_passed = challenger_f1 >= champion_f1
    latency_passed = challenger_latency <= MAX_P95_LATENCY

    print("\n========== PROMOTION GATE ==========")
    print("Recall improved:", recall_passed)
    print("F1 did not decrease:", f1_passed)
    print("Latency within budget:", latency_passed)

    # Promote only if all conditions pass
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
        return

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

    except Exception as error:
        print("\nPROMOTION FAILED!")
        print("Error:", error)
        raise


# ==========================================
# 4. Entry Point
# ==========================================

if __name__ == "__main__":
    main()
