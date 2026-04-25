# Technical Documentation

## 1. Project Structure

- `run.py`: Application entry point
- `app/`: Flask application package
  - `__init__.py`: App factory, configuration, DB init, blueprint registration
  - `models.py`: SQLAlchemy models (`User`, `ModelRun`, `Alert`)
  - `auth.py`: Login/Register/Logout routes
  - `main.py`: Dashboard, training, detection, alerts, reports, admin routes
  - `ml.py`: ML preprocessing, training, model save/load, threat detection
  - `templates/`: HTML pages
  - `static/`: CSS
- `data/`: Sample datasets and converted NSL-KDD CSV files
- `scripts/prepare_nsl_kdd.py`: NSL-KDD raw → CSV converter
- `tests/`: Pytest tests

## 2. Key Endpoints

- `/login` (GET/POST): login
- `/register` (GET/POST): register
- `/dashboard` (GET): dashboard
- `/train` (GET/POST): upload dataset and train model
- `/detect` (GET/POST): upload dataset and run detection
- `/alerts` (GET): alert history
- `/reports` (GET): report page
- `/reports/alerts.csv` (GET): export CSV
- `/reports/alerts.pdf` (GET): export PDF
- `/admin` (GET): admin dashboard (admin-only)

## 3. Data Flow

1) User uploads a CSV dataset.
2) ML engine preprocesses data:
   - numeric coercion
   - one-hot encoding
   - missing value imputation
3) Training:
   - train Isolation Forest (or Random Forest if labels exist)
   - store metrics
   - save model + feature columns
4) Detection:
   - preprocess new dataset using the stored feature schema
   - compute anomaly flag + anomaly score
   - map anomalies to severity
   - store alerts in DB
5) Reporting:
   - export alerts to CSV/PDF

## 4. Configuration

- DB path defaults to: `instance/app.db`
- Uploads: `instance/uploads/`
- Models: `instance/models/`
- Reports: `instance/reports/`

Environment variables (optional):
- `SECRET_KEY`
- `DATABASE_URL`

## 5. Notes for Academic Submission

- For strong evaluation story:
  - Train on `data/nsl_kdd_train_20p.csv`
  - Detect on `data/nsl_kdd_test.csv`
  - Discuss number of alerts, examples of high risk alerts, and report export

- Mention why Isolation Forest:
  - unsupervised
  - handles mixed features after encoding
  - produces anomaly scores
