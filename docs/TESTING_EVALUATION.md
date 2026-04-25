# Testing & Model Evaluation (MCA)

## 1. Functional Test Cases

| Test Case ID | Scenario | Input | Expected Output |
|---|---|---|---|
| FT-01 | Register new user | Username + Password | User created; first user becomes Admin |
| FT-02 | Login success | Valid credentials | Redirect to Dashboard |
| FT-03 | Login failure | Invalid credentials | Error message: Invalid username or password |
| FT-04 | Train Isolation Forest | CSV without label | Training completes; metrics show contamination + samples |
| FT-05 | Train Random Forest (labeled) | CSV with `label` | Training completes; accuracy/precision/recall/confusion matrix shown |
| FT-06 | Detect threats with trained model | Upload CSV | Results page + alerts inserted |
| FT-07 | Export CSV report | Click export | File downloads `alerts.csv` |
| FT-08 | Export PDF report | Click export | File downloads `alerts.pdf` |
| FT-09 | Access Admin as Analyst | Analyst role | Access denied message |
| FT-10 | Invalid dataset upload | Non-CSV file | Error message |

## 2. ML Metrics (Definitions)

Assume binary classification:
- **Positive class** = Attack / Anomaly (`label=1`)
- **Negative class** = Normal (`label=0`)

Let:
- TP = True Positives
- TN = True Negatives
- FP = False Positives
- FN = False Negatives

### 2.1 Accuracy
$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

### 2.2 Precision
$$\text{Precision} = \frac{TP}{TP + FP}$$

### 2.3 Recall
$$\text{Recall} = \frac{TP}{TP + FN}$$

### 2.4 Confusion Matrix
A 2x2 matrix:
- Row = actual
- Column = predicted

## 3. How evaluation works in this application

- If the uploaded dataset contains a label-like column (e.g., `label`), the app computes metrics.
- For Isolation Forest, anomalies are treated as predicted attacks.

Academic note:
- For simplicity, the training page computes metrics on the training dataset.
- For a stronger MCA report, demonstrate generalization by:
  - Train on `data/nsl_kdd_train_20p.csv`
  - Detect on `data/nsl_kdd_test.csv`
  - Discuss alert counts and sample anomalies

## 4. Unit Test Included
A minimal automated test verifies:
- Training Isolation Forest
- Saving/loading the model
- Running detection

Test file:
- `tests/test_ml.py`

Command:
```bash
pytest -q
```
