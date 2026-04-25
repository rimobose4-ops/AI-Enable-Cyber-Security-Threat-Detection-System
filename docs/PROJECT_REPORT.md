# AI Enabled Cybersecurity Threat Detection System Using Machine Learning

## 1. Abstract
This project is a simplified, academic-friendly Intrusion Detection System (IDS) web application that monitors uploaded security event logs (CSV), learns patterns of normal behavior using Machine Learning, detects suspicious/malicious activities, and generates alerts and reports. The implementation uses a Python Flask web application, an ML engine (Isolation Forest for anomaly detection, optional Random Forest for labeled classification), SQLite for persistent storage, and basic reporting (CSV/PDF).

## 2. Problem Statement
Manual monitoring of system/network logs is time-consuming and error-prone. Small organizations and educational environments often lack advanced SIEM/EDR platforms, but still need early detection of suspicious behaviors such as brute-force login attempts, scans, and anomalous traffic patterns.

## 3. Objectives
- Build a working web application to upload and analyze security log datasets.
- Train a Machine Learning model to learn normal patterns and detect anomalies.
- Generate and store alerts with severity levels and timestamps.
- Provide logs/history and report export (CSV/PDF).
- Provide model evaluation metrics (Accuracy/Precision/Recall/Confusion Matrix) for labeled datasets.

## 4. Scope
### In scope (Phase 1)
- Dataset-driven monitoring (CSV upload) instead of real-time packet capture.
- Isolation Forest based anomaly detection.
- Web UI for login, training, detection, alerts, and admin.
- SQLite-based persistence.

### Out of scope (future enhancements)
- Full real-time packet capture (PCAP/Zeek/Suricata live stream).
- Automated response/IPS blocking.
- SIEM integrations (Splunk/ELK) and correlation rules.
- Role-based permissions beyond basic admin/analyst.

## 5. Technology Stack
- Backend: Python 3.11, Flask
- ML/Data: Scikit-learn, Pandas, NumPy, Joblib
- Database: SQLite (via Flask-SQLAlchemy)
- Frontend: HTML + Bootstrap (CDN)
- Reports: CSV export, PDF export (ReportLab)

## 6. Dataset Selection (Recommended)
### Why NSL-KDD
NSL-KDD is widely used in IDS research and academic projects. It is labeled, easy to preprocess, and works well for both anomaly detection and classification demonstrations.

### Dataset files used
Converted files created by the project (already generated in this repository):
- `data/nsl_kdd_train.csv`
- `data/nsl_kdd_test.csv`
- `data/nsl_kdd_train_20p.csv` (recommended for faster live demo)

Conversion script:
- `scripts/prepare_nsl_kdd.py`

## 7. System Architecture
### High-level architecture
```mermaid
flowchart LR
  U[User/Admin] -->|Browser| UI[Flask UI]
  UI --> AUTH[Auth Module]
  UI --> TRAIN[Training Module]
  UI --> DETECT[Detection Module]
  UI --> REPORT[Reports Module]

  TRAIN --> ML[ML Engine]
  DETECT --> ML

  UI --> DB[(SQLite DB)]
  ML --> MODELS[(Saved Model Files)]
  REPORT --> FILES[(CSV/PDF Reports)]
```

### Components mapping (as per MCA modules)
1. **User Interface**: HTML templates + Bootstrap.
2. **Data Collection**: Upload CSV datasets (train/detect).
3. **AI Threat Detection Engine**: ML preprocessing + model training + anomaly scoring.
4. **Alert & Reporting**: Alerts stored in DB + export to CSV/PDF.
5. **Model Evaluation**: If labels exist, computes Accuracy/Precision/Recall/Confusion Matrix.
6. **Admin Dashboard**: List users and model runs.

## 8. Implementation Details (Module-wise)

### 8.1 User Interface
Templates:
- `app/templates/login.html`: Login screen
- `app/templates/register.html`: Registration (first user becomes Admin)
- `app/templates/dashboard.html`: Summary and recent alerts
- `app/templates/train.html`: Upload dataset + train model + view metrics
- `app/templates/detect.html`: Upload dataset + run detection
- `app/templates/results.html`: Top suspicious events list + summary
- `app/templates/alerts.html`: Alerts history (logs)
- `app/templates/reports.html`: Export CSV/PDF
- `app/templates/admin.html`: Admin dashboard

### 8.2 Authentication & Roles
- Uses `flask-login`.
- Two roles supported:
  - `admin`
  - `analyst`
- First registered account is automatically set to Admin.

Core code:
- `app/auth.py`
- `app/models.py` (`User` model)

### 8.3 Data Collection (CSV Upload)
- Training upload endpoint: `/train` (POST)
- Detection upload endpoint: `/detect` (POST)

Files are stored under:
- `instance/uploads/`

### 8.4 ML Threat Detection Engine
Core ML code:
- `app/ml.py`

#### 8.4.1 Feature Handling
The ML pipeline is designed to work with typical log-like columns:
- Numeric fields: `port`, `packet_size`, `request_frequency`, `failed_logins`, etc.
- IP fields: automatically converted to integers when column name includes `ip`.
- Timestamp fields: converted to epoch seconds when column name includes `time`, `timestamp`, or `date`.
- Categorical fields: one-hot encoded using `pandas.get_dummies()`.
- Missing values: filled with median (or 0 as fallback).

#### 8.4.2 Algorithms
- **Isolation Forest (default)**
  - Unsupervised anomaly detection
  - Trains on feature distribution and identifies outliers
  - Output: normal vs anomaly

- **Random Forest (optional)**
  - Supervised classifier
  - Requires a label column (e.g., `label` = 0/1)

#### 8.4.3 Labels and Evaluation
If a dataset contains a label-like column (`label`, `target`, `is_attack`, etc.), the app:
- Uses it for evaluation metrics
- Metrics shown:
  - Accuracy
  - Precision
  - Recall
  - Confusion Matrix

Note (academic): For simplicity, metrics are computed on the same dataset that was uploaded for training. For a stronger report, use:
- Train on `data/nsl_kdd_train_20p.csv`
- Detect and discuss results on `data/nsl_kdd_test.csv`

#### 8.4.4 Risk Severity
For Isolation Forest, anomaly scores are converted into risk bands:
- High: top ~5% of anomalies
- Medium: next ~15% of anomalies
- Low: remaining anomalies

### 8.5 Alert & Reporting System
Alerts are created during detection and stored in SQLite.
- Alerts page: `/alerts`
- Export:
  - `/reports/alerts.csv`
  - `/reports/alerts.pdf`

Tables:
- `Alert`: risk, threat type, timestamp, source IP
- `ModelRun`: training history and metrics

### 8.6 Admin Dashboard
Admin-only page:
- `/admin`

Shows:
- Users
- Recent model runs

## 9. Database Design (SQLite)
- Database file: `instance/app.db`

Tables (simplified):
- `user`: id, username, email, role, password_hash, created_at
- `model_run`: id, created_at, algorithm, status, metrics_json, model_path, dataset_name
- `alert`: id, created_at, source_ip, risk, threat_type, details, dataset_name

## 10. How to Run (Windows)
1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start the app:
```bash
python run.py
```

3. Open: http://127.0.0.1:5000

## 11. Demo Steps (Recommended)
1. Register (first user becomes Admin).
2. Model Training:
   - Upload `data/nsl_kdd_train_20p.csv`
   - Select Isolation Forest
   - Click Train
3. Threat Detection:
   - Upload `data/nsl_kdd_test.csv`
   - Run Detection
4. Dashboard shows alerts.
5. Go to Logs & Alerts → export CSV/PDF.

## 12. Limitations
- Uses dataset upload (not continuous real-time monitoring).
- Isolation Forest may flag rare-but-benign events as anomalies (false positives).
- Label-based metrics (when available) are computed on the uploaded training set for simplicity.

## 13. Future Enhancements
- Real-time log collection (Sysmon, Windows Event Logs, Zeek, Suricata).
- Train/test split and cross-validation.
- Explainability (feature importance/SHAP for supervised models).
- Automated response (block IP, disable account) with safety controls.
- Better multi-tenant RBAC.

## 14. References
- Scikit-learn documentation (IsolationForest, RandomForestClassifier)
- NSL-KDD dataset (academic IDS dataset)
