
import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")
client = MlflowClient()

EXPERIMENT_NAME = "StudySense"
TEST_MODEL_NAME = "StudySense-Gate-Test"

# 1. Get the existing experiment
experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

if experiment is None:
    raise Exception("StudySense experiment was not found.")

# 2. Get the real champion
real_champion = client.get_model_version_by_alias(
    name="StudySense",
    alias="champion"
)

# 3. Load the existing champion model
champion_model = mlflow.sklearn.load_model(
    real_champion.source
)

# 4. Create a separate test registry
try:
    client.create_registered_model(TEST_MODEL_NAME)
except Exception:
    print("Test registry already exists.")

# 5. Register the existing model in the test registry
test_champion = mlflow.register_model(
    model_uri=real_champion.source,
    name=TEST_MODEL_NAME
)

client.set_registered_model_alias(
    name=TEST_MODEL_NAME,
    alias="champion",
    version=test_champion.version
)

# 6. Create a synthetic challenger with a model artifact
with mlflow.start_run(
    experiment_id=experiment.experiment_id,
    run_name="Promotion Gate Test Challenger"
):
    mlflow.log_metric("recall", 0.95)
    mlflow.log_metric("f1_score", 0.88)
    mlflow.log_metric("p95_latency_ms", 10.0)

    mlflow.sklearn.log_model(
        sk_model=champion_model,
        name="model"
    )

print("Test champion version:", test_champion.version)
print("Synthetic challenger created successfully.")
print("Real StudySense champion was not changed.")
