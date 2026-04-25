# AI Enabled Cybersecurity Threat Detection System (MCA)

Academic-friendly Flask + ML (Isolation Forest) app:
- Upload CSV logs
- Train model (anomaly detection)
- Detect suspicious/malicious activity
- Store alerts in SQLite
- Export reports (CSV/PDF)

## Run

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Start the web app

```bash
python run.py
```

Open: http://127.0.0.1:5000

## Sample datasets

Sample CSVs are provided in `data/`.
- `sample_network_logs_labeled.csv` includes a `label` column (0=normal, 1=attack) so the app can show ML evaluation metrics.
- `sample_network_logs_unlabeled.csv` has no labels; the app will still train and detect anomalies.

## Recommended MCA dataset (best fit for demo): NSL-KDD

NSL-KDD is a classic academic IDS dataset that is:
- Small enough to demo live
- Labeled (so you can show Accuracy / Precision / Recall / Confusion Matrix)
- CSV-friendly with a mix of numeric + categorical features

### How to use NSL-KDD with this app

1) Download NSL-KDD files (you need at least `KDDTrain+.txt` and optionally `KDDTest+.txt`).

2) Convert the raw `.txt` file into a headered CSV with a binary `label` column:

```bash
python scripts/prepare_nsl_kdd.py --input path/to/KDDTrain+.txt --output data/nsl_kdd_train.csv
```

If you want a faster live demo, convert the smaller 20% split:

```bash
python scripts/prepare_nsl_kdd.py --input path/to/KDDTrain+_20Percent.txt --output data/nsl_kdd_train_20p.csv
```

To create a separate detection/evaluation dataset:

```bash
python scripts/prepare_nsl_kdd.py --input path/to/KDDTest+.txt --output data/nsl_kdd_test.csv
```

3) In the web UI:
- Go to **Model Training** → upload `data/nsl_kdd_train_20p.csv` (fast) or `data/nsl_kdd_train.csv` (full) → choose **Isolation Forest** (or **Random Forest** for labeled demo)
- Go to **Threat Detection** → upload `data/nsl_kdd_test.csv` to generate alerts

## Notes

- Default DB: `instance/app.db`
- Uploaded CSVs: `instance/uploads/`
- Saved models: `instance/models/`
- Generated reports: `instance/reports/`

## Documentation (for submission)

- `docs/PROJECT_REPORT.md`
- `docs/DIAGRAMS.md`
- `docs/USER_MANUAL.md`
- `docs/TECHNICAL_DOCUMENTATION.md`
- `docs/TESTING_EVALUATION.md`
- `docs/VIVA_QUESTIONS.md`
- `docs/SUBMISSION_CHECKLIST.md`
