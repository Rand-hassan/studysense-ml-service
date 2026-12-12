
import os

import pandas as pd
import numpy as np
import mlflow
import mlflow.sklearn

from pathlib import Path
from time import perf_counter

from mlflow.models import infer_signature

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


# ==========================================
# MLflow Setup
# ==========================================

TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
)

mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment("StudySense")


# ==========================================
# Load Dataset
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    PROJECT_ROOT / "data" / "raw" / "student-mat.csv",
    sep=";"
)


# ==========================================
# Create Target
# ==========================================

df["risk"] = (df["G3"] < 10).astype(int)


# ==========================================
# Features
# ==========================================

features = [
    "age",
    "studytime",
    "failures",
    "absences",
    "G1",
    "G2",
    "schoolsup",
    "famsup",
    "internet"
]

X = df[features]
y = df["risk"]


numeric_features = [
    "age",
    "studytime",
    "failures",
    "absences",
    "G1",
    "G2"
]

categorical_features = [
    "schoolsup",
    "famsup",
    "internet"
]


# ==========================================
# Split Data
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# ==========================================
# Define Models
# ==========================================

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ),

    "Decision Tree": DecisionTreeClassifier(
        random_state=42,
        class_weight="balanced"
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced"
    )
}


# ==========================================
# Train and Log Experiments
# ==========================================

for name, model in models.items():

    # Create a fresh preprocessor for each model
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), numeric_features),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features
            )
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ]
    )

    # Start a separate MLflow run
    with mlflow.start_run(run_name=name):

        # Train model
        pipeline.fit(X_train, y_train)

        # Predict
        predictions = pipeline.predict(X_test)

        # Calculate metrics
        accuracy = accuracy_score(y_test, predictions)

        precision = precision_score(
            y_test,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            y_test,
            predictions,
            zero_division=0
        )

        f1 = f1_score(
            y_test,
            predictions,
            zero_division=0
        )

        # Measure inference latency
        sample = X_test.iloc[[0]]

        # Warm-up predictions
        for _ in range(10):
            pipeline.predict(sample)

        latency_times = []

        # Measure 200 single-record predictions
        for _ in range(200):

            start_time = perf_counter()

            pipeline.predict(sample)

            end_time = perf_counter()

            latency_times.append(
                (end_time - start_time) * 1000
            )

        p95_latency = float(
            np.percentile(latency_times, 95)
        )

        # Confusion matrix
        cm = confusion_matrix(y_test, predictions)

        # Print results
        print(f"\n========== {name} ==========")
        print("Accuracy:", round(accuracy, 3))
        print("Precision:", round(precision, 3))
        print("Recall:", round(recall, 3))
        print("F1 Score:", round(f1, 3))
        print("P95 Latency (ms):", round(p95_latency, 3))
        print("\nConfusion Matrix:")
        print(cm)

        # Log parameters
        mlflow.log_param("model_name", name)
        mlflow.log_param("test_size", 0.2)
        mlflow.log_param("split_random_state", 42)
        mlflow.log_param(
            "target_definition",
            "G3 < 10 = High Risk"
        )

        mlflow.log_params(model.get_params(deep=False))

        # Log metrics
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("precision", precision)
        mlflow.log_metric("recall", recall)
        mlflow.log_metric("f1_score", f1)
        mlflow.log_metric("p95_latency_ms", p95_latency)

        # Log confusion matrix as an artifact
        cm_text = (
            "Rows = Actual classes (0, 1)\n"
            "Columns = Predicted classes (0, 1)\n"
            f"{cm}"
        )

        mlflow.log_text(
            cm_text,
            "confusion_matrix.txt"
        )

        # Log model signature
        signature = infer_signature(
            X_train,
            pipeline.predict(X_train)
        )

        mlflow.sklearn.log_model(
            sk_model=pipeline,
            name="model",
            signature=signature,
            input_example=X_train.head(3),
            serialization_format="cloudpickle"
        )

        print(f"MLflow Run logged successfully: {name}")


print("\nAll experiments have been logged to MLflow!")
