# Submission Checklist (MCA)

## A. What to include in the final submission
- Project title page
- Abstract
- Problem statement
- Objectives
- Scope
- System architecture diagram
- Module-wise explanation
- Dataset details + preprocessing
- Algorithm details (Isolation Forest)
- Screenshots (Login, Dashboard, Training, Detection Results, Alerts, Reports, Admin)
- Test cases table + testing results
- Model evaluation (Accuracy/Precision/Recall/Confusion Matrix) for labeled datasets
- Conclusion + future scope
- References

## B. Files already prepared in this repository
- Main report: `docs/PROJECT_REPORT.md`
- User manual: `docs/USER_MANUAL.md`
- Testing & evaluation: `docs/TESTING_EVALUATION.md`
- Technical docs: `docs/TECHNICAL_DOCUMENTATION.md`
- Viva Q&A: `docs/VIVA_QUESTIONS.md`

## C. Live demo flow (3–5 minutes)
1) Register and login
2) Train model using `data/nsl_kdd_train_20p.csv` (Isolation Forest)
3) Run detection on `data/nsl_kdd_test.csv`
4) Show alerts on Dashboard and Alerts page
5) Export CSV/PDF reports
6) (Optional) Open Admin dashboard

## D. Commands
- Run app: `python run.py`
- Run tests: `pytest -q`
