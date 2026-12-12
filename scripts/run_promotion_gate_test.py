
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")
client = MlflowClient()

MODEL_NAME = "StudySense-Gate-Test"
EXPERIMENT_NAME = "StudySense"

MAX_P95_LATENCY = 50.0
CHALLENGER_RUN_NAME = "Promotion Gate Test Challenger"

# 1. Get experiment
experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

if experiment is None:
    raise Exception("Experiment not found.")

# 2. Get challenger run
runs = mlflow.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string=f"tags.mlflow.runName = '{CHALLENGER_RUN_NAME}'",
    order_by=["start_time DESC"],
    max_results=1
)

if runs.empty:
    raise Exception("Challenger run not found.")

challenger = runs.iloc[0]
challenger_run_id = challenger["run_id"]

challenger_recall = challenger["metrics.recall"]
challenger_f1 = challenger["metrics.f1_score"]
challenger_latency = challenger["metrics.p95_latency_ms"]

# 3. Get test champion
champion_version = client.get_model_version_by_alias(
    name=MODEL_NAME,
    alias="champion"
)

champion_run = client.get_run(champion_version.run_id)

champion_recall = champion_run.data.metrics["recall"]
champion_f1 = champion_run.data.metrics["f1_score"]

# 4. Check conditions
recall_passed = challenger_recall > champion_recall
f1_passed = challenger_f1 >= champion_f1
latency_passed = challenger_latency <= MAX_P95_LATENCY

print("\n========== PROMOTION GATE TEST ==========")
print("Challenger Recall:", challenger_recall)
print("Champion Recall:", champion_recall)
print("Recall improved:", recall_passed)

print("Challenger F1:", challenger_f1)
print("Champion F1:", champion_f1)
print("F1 did not decrease:", f1_passed)

print("Challenger P95:", challenger_latency)
print("Latency within budget:", latency_passed)

# 5. Promote if all conditions pass
if recall_passed and f1_passed and latency_passed:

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
