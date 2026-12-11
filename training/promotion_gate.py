
import mlflow
from mlflow import MlflowClient

# MLflow setup
mlflow.set_tracking_uri("http://127.0.0.1:5000")

client = MlflowClient()

MODEL_NAME = "StudySense"
EXPERIMENT_NAME = "StudySense"

# Promotion thresholds
MAX_P95_LATENCY = 50.0

# Select the challenger model
CHALLENGER_RUN_NAME = "Logistic Regression"


# 1. Get experiment
experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

if experiment is None:
    raise Exception("StudySense experiment was not found.")


# 2. Get the latest challenger run
runs = mlflow.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string=(
        f"tags.mlflow.runName = '{CHALLENGER_RUN_NAME}'"
    ),
    order_by=["start_time DESC"],
    max_results=1
)

if runs.empty:
    raise Exception("No challenger run found.")

challenger = runs.iloc[0]

challenger_run_id = challenger["run_id"]

challenger_recall = challenger["metrics.recall"]
challenger_f1 = challenger["metrics.f1_score"]
challenger_latency = challenger["metrics.p95_latency_ms"]

print("\n========== CHALLENGER ==========")
print("Model:", CHALLENGER_RUN_NAME)
print("Recall:", challenger_recall)
print("F1 Score:", challenger_f1)
print("P95 Latency:", challenger_latency, "ms")


# 3. Get current champion
champion_version = client.get_model_version_by_alias(
    name=MODEL_NAME,
    alias="champion"
)

champion_run = client.get_run(champion_version.run_id)

champion_recall = champion_run.data.metrics["recall"]
champion_f1 = champion_run.data.metrics["f1_score"]

print("\n========== CURRENT CHAMPION ==========")
print("Version:", champion_version.version)
print("Recall:", champion_recall)
print("F1 Score:", champion_f1)


# 4. Check promotion conditions
recall_passed = challenger_recall > champion_recall

f1_passed = challenger_f1 >= champion_f1

latency_passed = challenger_latency <= MAX_P95_LATENCY

print("\n========== PROMOTION GATE ==========")

print("Recall improved:", recall_passed)
print("F1 did not decrease:", f1_passed)
print("Latency within budget:", latency_passed)


# 5. Promote only if all conditions pass
if recall_passed and f1_passed and latency_passed:

    print("\nAll conditions passed. Promoting model...")

    model_uri = f"runs:/{challenger_run_id}/model"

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

else:

    print("\nPROMOTION REJECTED!")
    print("The current champion will remain unchanged.")

    if not recall_passed:
        print("- Recall did not improve.")

    if not f1_passed:
        print("- F1 Score decreased.")

    if not latency_passed:
        print("- P95 latency exceeded 50 ms.")
