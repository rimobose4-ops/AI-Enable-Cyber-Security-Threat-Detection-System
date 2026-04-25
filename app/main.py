from __future__ import annotations

import json
from datetime import datetime, time, timedelta
from pathlib import Path

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required

from . import db
from .ml import detect_threats, load_model, metrics_to_json, save_model, train_model
from .models import Alert, ModelRun, User

main_bp = Blueprint("main", __name__)


def _is_admin() -> bool:
    return bool(getattr(current_user, "role", "") == "admin")


@main_bp.get("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.get("/dashboard")
@login_required
def dashboard():
    alert_count = Alert.query.count()
    model_run = ModelRun.query.order_by(ModelRun.created_at.desc()).first()
    latest_alerts = Alert.query.order_by(Alert.created_at.desc()).limit(10).all()

    # Chart data: alerts by risk for the last 7 days (including today)
    today = datetime.utcnow().date()
    start_day = today - timedelta(days=6)
    start_dt = datetime.combine(start_day, time.min)
    alerts_7d = (
        Alert.query.filter(Alert.created_at >= start_dt)
        .order_by(Alert.created_at.asc())
        .all()
    )

    days = [start_day + timedelta(days=i) for i in range(7)]
    labels = [d.strftime("%d-%b") for d in days]
    by_day_risk: dict[str, dict[str, int]] = {
        d.isoformat(): {"Low": 0, "Medium": 0, "High": 0} for d in days
    }
    for a in alerts_7d:
        dkey = a.created_at.date().isoformat()
        if dkey in by_day_risk and a.risk in ("Low", "Medium", "High"):
            by_day_risk[dkey][a.risk] += 1

    chart_low = [by_day_risk[d.isoformat()]["Low"] for d in days]
    chart_medium = [by_day_risk[d.isoformat()]["Medium"] for d in days]
    chart_high = [by_day_risk[d.isoformat()]["High"] for d in days]

    return render_template(
        "dashboard.html",
        alert_count=alert_count,
        model_run=model_run,
        latest_alerts=latest_alerts,
        chart_labels=labels,
        chart_low=chart_low,
        chart_medium=chart_medium,
        chart_high=chart_high,
        is_admin=_is_admin(),
    )


@main_bp.get("/train")
@login_required
def train_get():
    model_run = ModelRun.query.order_by(ModelRun.created_at.desc()).first()
    metrics = None
    if model_run and model_run.metrics_json:
        try:
            metrics = json.loads(model_run.metrics_json)
        except Exception:
            metrics = None

    return render_template("train.html", model_run=model_run, metrics=metrics)


@main_bp.post("/train")
@login_required
def train_post():
    file = request.files.get("dataset")
    algorithm = (request.form.get("algorithm") or "isolation_forest").strip()
    contamination = float(request.form.get("contamination") or 0.05)

    if not file or not file.filename:
        flash("Please upload a CSV dataset", "danger")
        return redirect(url_for("main.train_get"))

    uploads_dir = Path(current_app.config["UPLOAD_FOLDER"])
    dataset_path = uploads_dir / f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    file.save(dataset_path)

    run = ModelRun()
    run.created_by_user_id = current_user.id
    run.algorithm = algorithm
    run.status = "running"
    run.dataset_name = file.filename
    db.session.add(run)
    db.session.commit()

    try:
        model, bundle, metrics = train_model(
            dataset_path=dataset_path,
            algorithm=algorithm,
            contamination=contamination,
        )

        models_dir = Path(current_app.config["MODEL_FOLDER"])
        model_path = models_dir / f"model_run_{run.id}.joblib"
        save_model(model, bundle, model_path)

        run.status = "completed"
        run.model_path = str(model_path)
        run.metrics_json = metrics_to_json(metrics)
        db.session.commit()

        flash("Model training completed", "success")
    except Exception as e:
        run.status = "failed"
        run.metrics_json = json.dumps({"error": str(e)})
        db.session.commit()
        flash(f"Training failed: {e}", "danger")

    return redirect(url_for("main.train_get"))


def _latest_model_path() -> str | None:
    run = (
        ModelRun.query.filter(ModelRun.status == "completed")
        .order_by(ModelRun.created_at.desc())
        .first()
    )
    return run.model_path if run else None


@main_bp.get("/detect")
@login_required
def detect_get():
    return render_template("detect.html", has_model=_latest_model_path() is not None)


@main_bp.post("/detect")
@login_required
def detect_post():
    model_path = _latest_model_path()
    if not model_path:
        flash("Please train a model first", "warning")
        return redirect(url_for("main.train_get"))

    file = request.files.get("dataset")
    if not file or not file.filename:
        flash("Please upload a CSV dataset", "danger")
        return redirect(url_for("main.detect_get"))

    uploads_dir = Path(current_app.config["UPLOAD_FOLDER"])
    dataset_path = uploads_dir / f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    file.save(dataset_path)

    try:
        model, bundle = load_model(model_path)
        df_results, summary = detect_threats(model, bundle, dataset_path)

        # store alerts for non-normal risks
        created = 0
        for _, row in df_results.iterrows():
            risk = str(row.get("risk", "Normal"))
            if risk == "Normal":
                continue

            source_ip = None
            for col in df_results.columns:
                if "ip" in col.lower():
                    source_ip = str(row.get(col))
                    break

            alert = Alert()
            alert.source_ip = source_ip
            alert.risk = risk
            alert.threat_type = str(row.get("threat_type", "Anomalous Activity"))
            alert.details = f"anomaly_score={row.get('anomaly_score')}"
            alert.dataset_name = file.filename
            alert.created_by_user_id = current_user.id
            db.session.add(alert)
            created += 1

        db.session.commit()

        flash(f"Detection completed. Alerts created: {created}", "success")
        return render_template(
            "results.html",
            rows=df_results.to_dict(orient="records"),
            columns=list(df_results.columns),
            summary=summary,
        )
    except Exception as e:
        flash(f"Detection failed: {e}", "danger")
        return redirect(url_for("main.detect_get"))


@main_bp.get("/alerts")
@login_required
def alerts():
    alerts = Alert.query.order_by(Alert.created_at.desc()).limit(500).all()
    return render_template("alerts.html", alerts=alerts)


@main_bp.get("/reports")
@login_required
def reports():
    return render_template("reports.html")


@main_bp.get("/reports/alerts.csv")
@login_required
def report_alerts_csv():
    reports_dir = Path(current_app.config["REPORT_FOLDER"])
    reports_dir.mkdir(parents=True, exist_ok=True)

    path = reports_dir / "alerts.csv"
    alerts = Alert.query.order_by(Alert.created_at.desc()).all()

    import pandas as pd

    df = pd.DataFrame(
        [
            {
                "created_at": a.created_at.isoformat(),
                "source_ip": a.source_ip,
                "risk": a.risk,
                "threat_type": a.threat_type,
                "details": a.details,
                "dataset": a.dataset_name,
            }
            for a in alerts
        ]
    )
    df.to_csv(path, index=False)
    return send_file(path, as_attachment=True, download_name="alerts.csv")


@main_bp.get("/reports/alerts.pdf")
@login_required
def report_alerts_pdf():
    reports_dir = Path(current_app.config["REPORT_FOLDER"])
    reports_dir.mkdir(parents=True, exist_ok=True)

    path = reports_dir / "alerts.pdf"
    alerts = Alert.query.order_by(Alert.created_at.desc()).limit(200).all()

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.pdfgen import canvas
    except Exception as e:
        flash(f"PDF dependency missing: {e}", "danger")
        return redirect(url_for("main.reports"))

    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter

    y = height - 0.75 * inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(0.75 * inch, y, "Threat Alerts Report")

    y -= 0.5 * inch
    c.setFont("Helvetica", 9)

    for a in alerts:
        line = f"{a.created_at.strftime('%Y-%m-%d %H:%M:%S')} | {a.risk:<6} | {a.threat_type} | IP={a.source_ip or '-'}"
        c.drawString(0.75 * inch, y, line[:120])
        y -= 0.2 * inch
        if y < 1.0 * inch:
            c.showPage()
            y = height - 0.75 * inch
            c.setFont("Helvetica", 9)

    c.save()
    return send_file(path, as_attachment=True, download_name="alerts.pdf")


@main_bp.get("/admin")
@login_required
def admin():
    if not _is_admin():
        flash("Admin access required", "danger")
        return redirect(url_for("main.dashboard"))

    users = User.query.order_by(User.created_at.desc()).all()
    runs = ModelRun.query.order_by(ModelRun.created_at.desc()).limit(50).all()
    return render_template("admin.html", users=users, runs=runs)
