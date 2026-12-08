
import pandas as pd
from pathlib import Path

# تحديد مسار ملف البيانات
data_path = Path("data/raw/student-mat.csv")

# قراءة البيانات
df = pd.read_csv(data_path, sep=";")

print("\n========== DATASET SHAPE ==========")
print(df.shape)

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

print("\n========== FIRST 5 STUDENTS ==========")
print(df.head())

print("\n========== DATASET INFORMATION ==========")
df.info()

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE ROWS ==========")
print(df.duplicated().sum())

print("\n========== STATISTICAL SUMMARY ==========")
print(df.describe())

print("\n========== FINAL GRADE DISTRIBUTION ==========")
print(df["G3"].value_counts().sort_index())


# Create the target column
df["risk"] = (df["G3"] < 10).astype(int)

print("\n========== RISK DISTRIBUTION ==========")
print(df["risk"].value_counts())

print("\n========== RISK PERCENTAGES ==========")
print(df["risk"].value_counts(normalize=True) * 100)
