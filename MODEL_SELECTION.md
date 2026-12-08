
# Model Selection – StudySense

## 1. Objective

StudySense aims to identify students who may be at risk of poor academic performance.

The target variable is:
- 0: Low Risk (G3 >= 10)
- 1: High Risk (G3 < 10)

Recall is an important metric because failing to identify a high-risk student (False Negative) may prevent timely educational support.

## 2. Dataset and Features

The project uses the Mathematics dataset (`student-mat.csv`) from the UCI Student Performance dataset.

Selected features:
- age
- studytime
- failures
- absences
- G1
- G2
- schoolsup
- famsup
- internet

The target is derived from G3. G3 is excluded from the input features.

## 3. Evaluation Results

| Model | Accuracy | Precision | Recall | F1 Score |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.911 | 0.828 | 0.923 | 0.873 |
| Decision Tree | 0.848 | 0.792 | 0.731 | 0.760 |
| Random Forest | 0.911 | 0.852 | 0.885 | 0.868 |

### Confusion Matrices

**Logistic Regression**
```text
[[48, 5],
 [ 2, 24]]
```

**Decision Tree**
```text
[[48, 5],
 [ 7, 19]]
```

**Random Forest**
```text
[[49, 4],
 [ 3, 23]]
```

## 4. Selected Model

Logistic Regression is selected as the initial champion candidate.

It achieved:
- Accuracy: 91.1%
- Recall: 92.3%
- F1 Score: 87.3%
- False Negatives: 2

It detected 24 out of 26 high-risk students in the test set.

Although Random Forest achieved higher Precision (85.2%), Logistic Regression achieved higher Recall and F1 Score.

Since identifying high-risk students is a key objective of StudySense, Logistic Regression is preferred at this stage.

## 5. Limitations

The evaluation was performed using a single stratified train-test split.

The test set contains only 79 students, including 26 high-risk students. Therefore, the reported metrics may vary with different data splits.

Further evaluation and validation are required before final production deployment.

The model's prediction is intended as an early-support indicator, not a definitive judgment about a student's ability.
