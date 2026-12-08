
import mlflow
import joblib
from pathlib import Path

# Connect to the MLflow server
mlflow.set_tracking_uri("http://127.0.0.1:5000")

# Load the registered champion model
model_uri = "models:/StudySense@champion"
model = mlflow.sklearn.load_model(model_uri)

# Create the models folder if it does not exist
models_dir = Path("models")
models_dir.mkdir(exist_ok=True)

# Save the complete pipeline
output_path = models_dir / "studysense_model.joblib"
joblib.dump(model, output_path)

print("Model exported successfully!")
print("Saved at:", output_path)
