# User Manual (MCA Submission)

## 1. Who can use the system?
- **Admin**: Can access the Admin Dashboard (users + model runs).
- **Security Analyst**: Can train models, run detection, view alerts, export reports.

## 2. Installation (Windows)
1) Open terminal in the project folder.
2) Install packages:
```bash
pip install -r requirements.txt
```

## 3. Start the application
```bash
python run.py
```
Open: http://127.0.0.1:5000

## 4. First-time setup
1) Open the site.
2) Click **Create an account**.
3) Register. The first user becomes **Admin** automatically.
4) Login.

## 5. Dashboard
The dashboard shows:
- Total alerts
- Latest model training status
- Recent alerts

## 6. Model Training
1) Open **Model Training** menu.
2) Upload a CSV dataset.
3) Choose algorithm:
   - **Isolation Forest**: best default (no label required)
   - **Random Forest**: requires a `label` column (0=normal, 1=attack)
4) For Isolation Forest, set contamination (example: 0.05).
5) Click **Start Training**.
6) After completion, view training metrics (if labels exist).

Recommended datasets for demo:
- Fast training: `data/nsl_kdd_train_20p.csv`
- Full training: `data/nsl_kdd_train.csv`

## 7. Threat Detection
1) Open **Threat Detection** menu.
2) Upload a CSV dataset.
3) Click **Run Detection**.
4) The results page shows:
   - Total events analyzed
   - Total anomalies detected
   - Risk breakdown (Low/Medium/High)
   - Table of top suspicious events
5) Alerts are automatically stored and visible under **Logs & Alerts**.

Recommended detection dataset:
- `data/nsl_kdd_test.csv`

## 8. Logs & Alerts
- Open **Logs & Alerts** to view stored alerts.
- You can download:
  - CSV report
  - PDF report

## 9. Reports
- Open **Reports** to export alerts history.

## 10. Admin Dashboard
(Only visible for Admin role)
- View list of registered users
- View recent model runs

## 11. Troubleshooting
- If login fails: verify username/password.
- If training fails: ensure uploaded file is a valid CSV.
- If Random Forest fails: dataset must contain a `label` column.
- If PDF export fails: reinstall dependencies from `requirements.txt`.
