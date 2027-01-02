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

The target is derived from G3. G3 is excluded from the input features to prevent data leakage.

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

## 6. Promotion Gate

A promotion gate was implemented to ensure that a new model is promoted only when it satisfies all deployment conditions.

### 6.1 Promotion Conditions

A challenger model must satisfy all three conditions:

- Recall must improve over the current champion.
- F1 Score must not decrease.
- P95 inference latency must not exceed 50 ms.

### 6.2 Promotion Gate Implementation

The promotion gate includes the following validation steps:

- Retrieves the latest completed challenger run from MLflow.
- Validates the required metrics: Recall, F1 Score, and P95 Latency.
- Checks that a logged model artifact exists.
- Retrieves the current champion using the MLflow `champion` alias.
- Validates the champion's Recall and F1 Score.
- Compares the challenger against the current champion.
- Promotes the challenger only when all promotion conditions pass.

The implementation also uses separate helper functions for metric validation, run retrieval, model artifact validation, and champion retrieval.

The main promotion logic is executed through a `main()` entry point.

### 6.3 Rejection Tests

**Test 1: Logistic Regression**

| Metric | Challenger | Champion |
|---|---:|---:|
| Recall | 0.9231 | 0.9231 |
| F1 Score | 0.8727 | 0.8727 |
| P95 Latency | 10.38 ms | N/A |

Promotion conditions:

- Recall improved: False
- F1 did not decrease: True
- Latency within budget: True

**Result: PROMOTION REJECTED**

The challenger was rejected because its Recall did not improve over the current champion.

**Test 2: Decision Tree**

- Recall: 0.731
- F1 Score: 0.760
- P95 Latency: 6.21 ms

**Result: PROMOTION REJECTED**

The challenger was rejected because its Recall did not improve and its F1 Score decreased.

### 6.4 Successful Promotion Test (Synthetic Test)

A separate test registry named `StudySense-Gate-Test` was created to test the promotion acceptance process without modifying the actual StudySense Champion.

A synthetic challenger run was created with the following metrics:

| Metric | Challenger Value |
|---|---:|
| Recall | 0.95 |
| F1 Score | 0.88 |
| P95 Latency | 10.0 ms |

All promotion conditions were satisfied:

- Recall improved over the test champion.
- F1 Score did not decrease.
- P95 latency was below the 50 ms threshold.

**Result: PROMOTION SUCCESSFUL**

MLflow registered the challenger as Version 2 and updated the `champion` alias in the separate test registry.

The actual StudySense Champion was not modified.

Note: This was a synthetic test to verify the promotion mechanism. It does not represent a real model performance improvement.

### 6.5 Updated Promotion Gate Validation

The promotion gate implementation was further improved to:

- Retrieve the latest completed challenger run.
- Validate metric values and reject missing or invalid metrics.
- Select the latest logged model artifact associated with the challenger run.
- Verify the current champion before comparison.
- Separate the main execution logic from helper functions.

The improved implementation was executed successfully.

**Latest Logistic Regression Validation:**

| Metric | Challenger | Champion |
|---|---:|---:|
| Recall | 0.9231 | 0.9231 |
| F1 Score | 0.8727 | 0.8727 |
| P95 Latency | 10.38 ms | N/A |

**Result: PROMOTION REJECTED**

The rejection was expected because Recall did not improve.

The current champion was then independently verified using the MLflow Registry:

- Champion Version: 2
- Champion Run ID: `c2f97c56fe294e5ca7b6a9518bcc2c0b`

The champion version and run ID remained unchanged after the rejection.

### 6.6 Final Result

The promotion gate demonstrated both acceptance and rejection scenarios:

- Two real challenger runs were rejected because they did not satisfy the promotion conditions.
- One synthetic challenger was successfully promoted in the separate test registry.
- The improved promotion gate correctly rejected the latest Logistic Regression challenger.
- The actual StudySense Champion remained unchanged at Version 2.

The promotion gate's rejection path and synthetic acceptance mechanism were successfully validated.

A successful promotion using the improved implementation with a real challenger model remains to be verified.
## LLM Selection (Part 2)

We ran the same 12 golden questions on two models, one run each, on a local laptop.

| Criterion | qwen2.5:3b | qwen2.5:1.5b |
|---|---|---|
| Quality (8 model questions) | 8/8 | 5/8 |
| Arabic (3 model questions) | 3/3 | 1/3 |
| Latency (whole gate run) | 65 s | 56 s |
| Download size | 1.9 GB | about 1 GB |
| API cost | none, runs locally | none, runs locally |
| License | Qwen Research (non-commercial) | Apache 2.0 |
| Data residency | stays on our machine | stays on our machine |

Choice: qwen2.5:3b.
It passed the gate. The smaller model was a bit faster, but it failed the gate.
It gave a risk prediction when the student data was missing, and it was weak in Arabic.

Trade-off: the 3b license is for non-commercial use. This is fine for a university project.
For commercial use we would need a license or another model.
