from __future__ import annotations

import ipaddress
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score


LABEL_CANDIDATES = ["label", "target", "is_attack", "attack", "class"]


@dataclass
class ModelBundle:
    algorithm: str
    feature_columns: list[str]
    label_column: Optional[str]
    trained_at_utc: str


def _safe_lower(s: str) -> str:
    return s.strip().lower()


def load_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path)


def detect_label_column(df: pd.DataFrame) -> Optional[str]:
    lower_to_orig = {_safe_lower(c): c for c in df.columns}
    for candidate in LABEL_CANDIDATES:
        if candidate in lower_to_orig:
            return lower_to_orig[candidate]
    return None


def _ip_to_int(value: Any) -> float:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    s = str(value).strip()
    if not s:
        return np.nan
    try:
        return float(int(ipaddress.ip_address(s)))
    except Exception:
        return np.nan


def _datetime_to_epoch(value: Any) -> float:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    try:
        ts = pd.to_datetime(value, errors="coerce", utc=True)
        if pd.isna(ts):
            return np.nan
        return float(ts.value // 10**9)
    except Exception:
        return np.nan


def preprocess_fit_transform(df: pd.DataFrame, label_column: Optional[str]) -> Tuple[np.ndarray, Optional[np.ndarray], list[str]]:
    df = df.copy()

    y = None
    if label_column and label_column in df.columns:
        y_raw = df.pop(label_column)
        try:
            y = pd.to_numeric(y_raw, errors="coerce").fillna(0).astype(int).to_numpy()
        except Exception:
            y = None

    # Feature engineering for common log fields
    for col in list(df.columns):
        col_l = _safe_lower(col)
        if "ip" in col_l and df[col].dtype == object:
            df[col] = df[col].map(_ip_to_int)
        if any(k in col_l for k in ["time", "timestamp", "date"]):
            if df[col].dtype == object:
                df[col] = df[col].map(_datetime_to_epoch)

    # Numeric coercion
    for col in list(df.columns):
        if df[col].dtype != object:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # One-hot encode remaining object columns
    obj_cols = [c for c in df.columns if df[c].dtype == object]
    for c in obj_cols:
        df[c] = df[c].fillna("unknown")

    df = pd.get_dummies(df, columns=obj_cols, dummy_na=False)

    # Impute missing numeric values
    for col in df.columns:
        if df[col].isna().any():
            median = df[col].median(skipna=True)
            if pd.isna(median):
                median = 0
            df[col] = df[col].fillna(median)

    feature_columns = list(df.columns)
    X = df.to_numpy(dtype=float)
    return X, y, feature_columns


def preprocess_transform(df: pd.DataFrame, bundle: ModelBundle) -> np.ndarray:
    df = df.copy()

    if bundle.label_column and bundle.label_column in df.columns:
        df = df.drop(columns=[bundle.label_column])

    for col in list(df.columns):
        col_l = _safe_lower(col)
        if "ip" in col_l and df[col].dtype == object:
            df[col] = df[col].map(_ip_to_int)
        if any(k in col_l for k in ["time", "timestamp", "date"]):
            if df[col].dtype == object:
                df[col] = df[col].map(_datetime_to_epoch)

    for col in list(df.columns):
        if df[col].dtype != object:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    obj_cols = [c for c in df.columns if df[c].dtype == object]
    for c in obj_cols:
        df[c] = df[c].fillna("unknown")

    df = pd.get_dummies(df, columns=obj_cols, dummy_na=False)

    # align columns
    for col in bundle.feature_columns:
        if col not in df.columns:
            df[col] = 0

    extra_cols = [c for c in df.columns if c not in bundle.feature_columns]
    if extra_cols:
        df = df.drop(columns=extra_cols)

    df = df[bundle.feature_columns]

    for col in df.columns:
        if df[col].isna().any():
            median = df[col].median(skipna=True)
            if pd.isna(median):
                median = 0
            df[col] = df[col].fillna(median)

    return df.to_numpy(dtype=float)


def evaluate_binary_classifier(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, Any]:
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def train_model(
    dataset_path: str | Path,
    algorithm: str = "isolation_forest",
    contamination: float = 0.05,
    random_state: int = 42,
) -> tuple[Any, ModelBundle, dict[str, Any]]:
    df = load_csv(dataset_path)
    label_column = detect_label_column(df)

    X, y, feature_columns = preprocess_fit_transform(df, label_column)

    trained_at = datetime.utcnow().isoformat() + "Z"

    algorithm = algorithm.strip().lower()
    if algorithm == "random_forest":
        if y is None:
            raise ValueError("Random Forest requires a label column (e.g. 'label')")
        model = RandomForestClassifier(n_estimators=200, random_state=random_state)
        model.fit(X, y)
        y_pred = model.predict(X)
        metrics = {
            "note": "Metrics are computed on the training set (academic demo).",
            **evaluate_binary_classifier(y, y_pred),
        }
    else:
        model = IsolationForest(
            n_estimators=300,
            contamination=float(contamination),
            random_state=random_state,
        )
        model.fit(X)

        metrics = {
            "algorithm": "IsolationForest",
            "contamination": float(contamination),
            "trained_samples": int(X.shape[0]),
        }
        if y is not None:
            pred = model.predict(X)  # 1 normal, -1 anomaly
            y_pred = (pred == -1).astype(int)
            metrics.update(
                {
                    "note": "Label metrics assume anomaly==attack. Computed on training set (academic demo).",
                    **evaluate_binary_classifier(y, y_pred),
                }
            )

    bundle = ModelBundle(
        algorithm=algorithm,
        feature_columns=feature_columns,
        label_column=label_column,
        trained_at_utc=trained_at,
    )

    return model, bundle, metrics


def save_model(model: Any, bundle: ModelBundle, out_path: str | Path) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "bundle": asdict(bundle)}, out_path)


def load_model(path: str | Path) -> tuple[Any, ModelBundle]:
    payload = joblib.load(path)
    bundle = ModelBundle(**payload["bundle"])
    return payload["model"], bundle


def detect_threats(
    model: Any,
    bundle: ModelBundle,
    dataset_path: str | Path,
    top_n: int = 200,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    df_raw = load_csv(dataset_path)

    X = preprocess_transform(df_raw, bundle)

    summary: dict[str, Any] = {
        "total_events": int(len(df_raw)),
    }

    if hasattr(model, "predict"):
        pred = model.predict(X)
    else:
        raise ValueError("Model does not support predict")

    # Default: 1 normal, -1 anomaly (IsolationForest)
    is_anomaly = (pred == -1)

    # Score: higher anomaly_score => more suspicious
    if hasattr(model, "decision_function"):
        decision = model.decision_function(X)
        anomaly_score = (-decision).astype(float)
    else:
        anomaly_score = is_anomaly.astype(float)

    df = df_raw.copy()
    df["anomaly"] = is_anomaly
    df["anomaly_score"] = anomaly_score

    anomalies = df[df["anomaly"]].copy()
    summary["anomalies"] = int(len(anomalies))

    # Risk bands based on anomaly score percentiles within anomalies
    if len(anomalies) > 0:
        p80 = float(np.percentile(anomalies["anomaly_score"], 80))
        p95 = float(np.percentile(anomalies["anomaly_score"], 95))
    else:
        p80 = p95 = 0.0

    def risk_for_row(row: pd.Series) -> str:
        if not bool(row.get("anomaly", False)):
            return "Normal"
        score = float(row.get("anomaly_score", 0.0))
        if score >= p95:
            return "High"
        if score >= p80:
            return "Medium"
        return "Low"

    df["risk"] = df.apply(risk_for_row, axis=1)

    def threat_type_for_row(row: pd.Series) -> str:
        # Lightweight heuristics for academic demo
        for key in ("failed_logins", "failed login", "failed_login"):
            if key in [c.lower() for c in df.columns]:
                break
        # brute force hint
        if "failed" in " ".join([c.lower() for c in df.columns]):
            for c in df.columns:
                if "failed" in c.lower() and "login" in c.lower():
                    try:
                        if float(row.get(c, 0)) >= 5:
                            return "Brute Force Login Attempt"
                    except Exception:
                        pass
        # high request frequency hint
        for c in df.columns:
            if "frequency" in c.lower() or "rate" in c.lower():
                try:
                    if float(row.get(c, 0)) >= 100:
                        return "High Request Rate / Possible DDoS"
                except Exception:
                    pass
        return "Anomalous Activity"

    df["threat_type"] = df.apply(threat_type_for_row, axis=1)

    # Sort most suspicious first and keep top_n for display
    df_display = df.sort_values(by="anomaly_score", ascending=False).head(top_n)

    # Summary by risk
    summary["risk_breakdown"] = (
        df[df["risk"] != "Normal"]["risk"].value_counts().to_dict()
    )

    return df_display, summary


def metrics_to_json(metrics: dict[str, Any]) -> str:
    return json.dumps(metrics, indent=2, sort_keys=True)
