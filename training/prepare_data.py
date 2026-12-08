
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

# Load dataset
data_path = Path("data/raw/student-mat.csv")
df = pd.read_csv(data_path, sep=";")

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

# Separate X and y
X = df[features]
y = df["risk"]

# Split the dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Display split information
print("Training features:", X_train.shape)
print("Testing features:", X_test.shape)

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())
