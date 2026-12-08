
import pandas as pd
import mlflow
import mlflow.sklearn

from pathlib import Path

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




mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("StudySense")
mlflow.set_experiment("StudySense")




df = pd.read_csv(
    Path("data/raw/student-mat.csv"),
    sep=";"
)




df["risk"] = (df["G3"] < 10).astype(int)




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
    "age", "studytime", "failures",
    "absences", "G1", "G2"
]

categorical_features = [
    "schoolsup", "famsup", "internet"
]




X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)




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
            y_test, predictions, zero_division=0
        )
        recall = recall_score(
            y_test, predictions, zero_division=0
        )
        f1 = f1_score(
            y_test, predictions, zero_division=0
        )

        # Confusion matrix
        cm = confusion_matrix(y_test, predictions)

        # Print results
        print(f"\n========== {name} ==========")
        print("Accuracy:", round(accuracy, 3))
        print("Precision:", round(precision, 3))
        print("Recall:", round(recall, 3))
        print("F1 Score:", round(f1, 3))
        print("\nConfusion Matrix:")
        print(cm)

        # Log parameters
        mlflow.log_param("model_name", name)
        mlflow.log_param("test_size", 0.2)
        mlflow.log_param("split_random_state", 42)
        mlflow.log_param("target_definition", "G3 < 10 = High Risk")

        mlflow.log_params(model.get_params(deep=False))

        # Log metrics
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("precision", precision)
        mlflow.log_metric("recall", recall)
        mlflow.log_metric("f1_score", f1)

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
