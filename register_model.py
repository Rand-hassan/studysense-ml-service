
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")

client = MlflowClient()

experiment = mlflow.get_experiment_by_name("StudySense")

if experiment is None:
    raise Exception("StudySense experiment was not found.")

runs = mlflow.search_runs(
    experiment_ids=[experiment.experiment_id],
    order_by=["metrics.recall DESC"],
    max_results=10
)

if runs.empty:
    raise Exception("No runs found.")

best_run = runs.iloc[0]

print("Best Run ID:", best_run["run_id"])
print("Best Recall:", best_run["metrics.recall"])
print("Best F1 Score:", best_run["metrics.f1_score"])

logged_models = client.search_logged_models(
    experiment_ids=[experiment.experiment_id],
    filter_string=f"source_run_id = '{best_run['run_id']}'"
)

if not logged_models:
    raise Exception("No logged model found.")

best_model = logged_models[0]

model_name = "StudySense"

registered_model = mlflow.register_model(
    model_uri=best_model.model_uri,
    name=model_name
)

client.set_registered_model_alias(
    name=model_name,
    alias="champion",
    version=registered_model.version
)

print("\nModel registered successfully!")
print("Registered Model:", model_name)
print("Model Version:", registered_model.version)
print("Model Alias: champion")
