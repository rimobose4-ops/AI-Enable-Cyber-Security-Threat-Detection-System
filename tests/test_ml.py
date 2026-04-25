from pathlib import Path

from app.ml import detect_threats, load_model, save_model, train_model


def test_train_and_detect_isolation_forest(tmp_path: Path):
    dataset = Path("data/sample_network_logs_labeled.csv")
    model, bundle, metrics = train_model(dataset, algorithm="isolation_forest", contamination=0.2)
    assert "trained_samples" in metrics

    out = tmp_path / "model.joblib"
    save_model(model, bundle, out)

    model2, bundle2 = load_model(out)
    df_results, summary = detect_threats(model2, bundle2, dataset)

    assert summary["total_events"] > 0
    assert "risk_breakdown" in summary
    assert len(df_results) > 0
