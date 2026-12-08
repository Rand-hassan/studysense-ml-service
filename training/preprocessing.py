
import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder


# Load dataset
df = pd.read_csv(
    Path("data/raw/student-mat.csv"),
    sep=";"
)

# Create target
df["risk"] = (df["G3"] < 10).astype(int)

# Select features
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

# Identify feature types
numeric_features = [
    "age", "studytime", "failures",
    "absences", "G1", "G2"
]

categorical_features = [
    "schoolsup", "famsup", "internet"
]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create preprocessing steps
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

# Learn transformations from training data only
X_train_processed = preprocessor.fit_transform(X_train)

# Apply the same transformations to testing data
X_test_processed = preprocessor.transform(X_test)

print("Original training shape:", X_train.shape)
print("Processed training shape:", X_train_processed.shape)

print("Original testing shape:", X_test.shape)
print("Processed testing shape:", X_test_processed.shape)

print("\nPreprocessing completed successfully!")
