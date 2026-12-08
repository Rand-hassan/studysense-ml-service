# StudySense – Student Performance Risk Predictor

## Project Overview

StudySense is a machine learning project that predicts whether a student may be at risk of receiving a low final Mathematics grade. The goal is to help identify students who may benefit from early academic support.

The prediction is an indication of possible risk, not a definitive judgment of a student's ability.

## Dataset

- Source: [UCI Student Performance Dataset](https://archive.ics.uci.edu/dataset/320/student+performance)
- Dataset used: `student-mat.csv` (Mathematics)
- Target:
  - `High Risk (1)`: G3 < 10
  - `Low Risk (0)`: G3 >= 10
- `G3` is used to create the target and is not included as an input feature.

### Input Features

`age`, `studytime`, `failures`, `absences`, `G1`, `G2`, `schoolsup`, `famsup`, `internet`

## Repository Structure

```text
studysense-ml-service/
├── training/
│   ├── inspect_data.py
│   ├── prepare_data.py
│   ├── preprocessing.py
│   └── train.py
├── data/
│   └── raw/
│       └── student-mat.csv
├── models/
├── app/
├── dashboard/
├── tests/
├── docs/
├── k8s/
├── register_model.py
├── MODEL_SELECTION.md
├── requirements.txt
└── README.md
```

## Environment Setup (Windows PowerShell)

Python 3.12 is recommended.

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Model Training with MLflow

Start the MLflow tracking server from the project root:

```powershell
python -m mlflow server --backend-store-uri sqlite:///studysense_mlflow.db --default-artifact-root ./mlartifacts_sqlite --host 127.0.0.1 --port 5000
```

Keep this terminal running.

Open a second PowerShell terminal, activate the virtual environment, and run:

```powershell
python training/train.py
```

Open the MLflow UI at:

http://127.0.0.1:5000

The training script compares three candidate models:
- Logistic Regression
- Decision Tree
- Random Forest

## Model Selection and Registration

The current selected model is Logistic Regression.

Selection results are documented in `MODEL_SELECTION.md`.

To register the selected model and assign the `champion` alias, run:

```powershell
python register_model.py
```

The registered model name is:

`StudySense`

The model alias is:

`champion`

The current local registry has version 2 assigned to this alias.

**Important:** The MLflow database and model artifacts are currently stored locally. Other team members cannot access this local registry through GitHub. A shared MLflow tracking server or a separately shared model artifact is required for team-wide access.

## Current Model Results

| Metric | Logistic Regression |
|---|---:|
| Accuracy | 91.1% |
| Precision | 82.8% |
| Recall | 92.3% |
| F1 Score | 87.3% |

These results are based on the current test split and should be interpreted with