# Viva Questions & Answers (AI Enabled Cybersecurity Threat Detection System)

Use this as your viva preparation sheet. Answers are written for MCA-level clarity.

## A. Project Overview

### 1) What is the objective of your project?
To build an AI-enabled cybersecurity threat detection system that learns normal behavior from security logs/datasets and detects suspicious or malicious activities. It shows alerts, severity, and reports through a web dashboard.

### 2) What is the problem your project solves?
Organizations generate many logs (network/system/user activity). Manual monitoring is difficult. The project automates detection of abnormal patterns and provides early alerts.

### 3) Is your system IDS or IPS?
It is **IDS** (Intrusion Detection System) because it detects and alerts. It does not automatically block traffic (IPS behavior is future scope).

### 4) What is the scope of your working version?
CSV-based dataset upload → model training → anomaly detection → alert generation → logs/history → report export.

## B. Dataset & Data Handling

### 5) Which dataset did you use and why?
**NSL-KDD**, because it is a standard academic IDS dataset, labeled, easy to preprocess, and suitable for demonstrating ML evaluation metrics.

### 6) What kind of features are present in NSL-KDD?
Numeric (bytes, counts, rates) and categorical (protocol type, service, flag). The system one-hot encodes categorical values.

### 7) What preprocessing steps do you apply?
- Convert IP-like columns to numeric (if present)
- Convert timestamp-like columns to epoch seconds (if present)
- Convert numeric strings to numeric values
- One-hot encode categorical columns
- Fill missing values using median

### 8) Why do you need preprocessing?
ML algorithms expect consistent numerical input. Logs often contain mixed types, missing values, and categorical fields.

## C. Machine Learning

### 9) Which ML algorithm did you implement and why?
**Isolation Forest** for anomaly detection because it is easy to explain, works without labels, and is effective for outlier detection.

### 10) What is anomaly detection?
It is the task of identifying data points that significantly deviate from normal patterns. In cybersecurity, anomalies often indicate attacks or unusual behavior.

### 11) How does Isolation Forest work (conceptually)?
It isolates anomalies faster than normal points by randomly splitting features. Anomalies require fewer splits to isolate, so they get higher anomaly scores.

### 12) What is the meaning of the contamination parameter?
It is an estimate of the proportion of anomalies in the data (e.g., 0.05 means ~5% anomalies expected). It influences the threshold for classifying anomalies.

### 13) Why did you include Random Forest as an option?
To demonstrate supervised learning when labels are available. It helps in showing accuracy, precision, recall, and confusion matrix clearly.

### 14) What is the difference between supervised and unsupervised learning?
- Supervised: uses labeled data (normal/attack). Example: Random Forest.
- Unsupervised: uses unlabeled data to find patterns/outliers. Example: Isolation Forest.

### 15) What output does your ML engine produce?
For each event/row:
- anomaly flag
- anomaly score
- risk level (Low/Medium/High)
- threat type (basic heuristic)

## D. Evaluation Metrics

### 16) What is Accuracy?
The fraction of correct predictions among all predictions.

### 17) What is Precision?
Out of predicted attacks, how many were actually attacks. High precision means fewer false alerts.

### 18) What is Recall?
Out of actual attacks, how many were detected. High recall means fewer missed attacks.

### 19) What is a confusion matrix?
A table showing TP, TN, FP, FN counts. It helps understand false positives and false negatives.

### 20) Do you evaluate on separate test data?
In the demo, the training page computes metrics on the uploaded dataset for simplicity. For strong viva explanation, you should show training on NSL-KDD train and detection on NSL-KDD test.

## E. Web Application (Flask)

### 21) Why did you choose Flask?
Flask is lightweight, simple, and suitable for academic projects. It allows quick UI development and integration with ML code.

### 22) What modules/pages are implemented?
- Login/Register
- Dashboard
- Model Training Status
- Threat Detection Results
- Logs & Alerts
- Reports (CSV/PDF)
- Admin Dashboard

### 23) What database do you use and why?
SQLite because it is simple, file-based, and sufficient for academic demo. It stores users, model runs, and alerts.

### 24) How are models stored?
After training, the model and feature metadata are saved to `instance/models/` using Joblib.

## F. Security Considerations

### 25) Is your login secure?
Passwords are stored as hashes (not plain text). Sessions are handled by Flask-Login.

### 26) What are possible security improvements?
- Stronger password policy
- CSRF protection
- Input validation + file scanning
- HTTPS deployment
- Audit logging

## G. Results & Reporting

### 27) How does the alert severity work?
The system converts anomaly scores into percentiles for anomalies and labels them as Low/Medium/High risk.

### 28) What reports are generated?
- CSV report of alerts
- PDF report of alerts summary

## H. Limitations & Future Work

### 29) What are limitations of your system?
- Dataset-based upload, not continuous real-time monitoring
- Unsupervised anomaly detection can create false positives
- Metrics shown on training dataset for simplicity

### 30) What future enhancements will you add?
- Real-time log/traffic ingestion
- Better attack classification and MITRE mapping
- Train/test split and cross-validation
- Explainability and dashboards
- IPS-like automated response with safeguards

## I. Quick Technical Questions

### 31) What is overfitting?
When a model learns the training data too well (including noise) and performs poorly on unseen data.

### 32) Why is false positive important in IDS?
Too many false alerts cause alert fatigue and reduce trust in the system.

### 33) What is the trade-off between precision and recall?
Improving recall may increase false positives (lower precision). Improving precision may miss some attacks (lower recall).

### 34) Why is anomaly detection useful in cybersecurity?
Because new/unknown attacks may not match known signatures. Anomaly detection can highlight unusual patterns.

### 35) How do you justify using ML in your project?
ML learns patterns from historical data, adapts to behaviors, and can detect subtle or novel anomalies beyond fixed rule-based systems.
