import json

import joblib
import mlflow
import pandas as pd
import pandera as pa
import pytest
from mlflow.tracking import MlflowClient

from src.common.config import TECHNICAL_QUEUES, settings
from src.common.contracts import TicketDatasetSchema
from src.common.features import STAT_COLUMNS, extract_text_features


def test_extract_text_features_computes_expected_columns():
    df_stats = extract_text_features(["Router ERROR 502!", "Help me with billing"])
    assert list(df_stats.columns) == STAT_COLUMNS
    assert df_stats.loc[0, "char_length"] == len("Router ERROR 502!")
    assert df_stats.loc[0, "word_count"] == 3
    assert 0.0 <= df_stats.loc[0, "uppercase_ratio"] <= 1.0
    assert 0.0 <= df_stats.loc[0, "digit_ratio"] <= 1.0


def test_pandera_contract_accepts_valid_and_rejects_invalid():
    valid = pd.DataFrame(
        {
            "ticket_text": ["My NETGEAR router Wi-Fi connection keeps dropping."],
            "queue": ["Technical Support"],
            "priority": ["high"],
            "type": ["Incident"],
            "char_length": [49],
            "word_count": [8],
            "avg_word_length": [5.2],
            "uppercase_ratio": [0.2],
            "digit_ratio": [0.0],
        }
    )
    validated = TicketDatasetSchema.validate(valid)
    assert len(validated) == 1

    invalid = valid.copy()
    invalid.loc[0, "ticket_text"] = "ok"
    invalid.loc[0, "queue"] = "Unknown Queue"
    with pytest.raises(pa.errors.SchemaError):
        TicketDatasetSchema.validate(invalid)


def test_champion_model_artifacts_and_predictions():
    assert settings.model_file_path.exists(), "Execute `python -m src.training.train` antes dos testes."
    assert settings.metadata_file_path.exists()

    model = joblib.load(settings.model_file_path)
    metadata = json.loads(settings.metadata_file_path.read_text(encoding="utf-8"))

    assert metadata["mlflow_alias"] == "champion"
    assert metadata["technical_queues"] == sorted(list(TECHNICAL_QUEUES))

    samples = pd.DataFrame(
        {
            "ticket_text": [
                "My NETGEAR R7000 router firmware update failed and Wi-Fi keeps disconnecting.",
                "I was charged twice on my monthly invoice and need a billing refund.",
            ]
        }
    )
    preds = model.predict(samples)
    probs = model.predict_proba(samples)

    assert preds[0] == "Technical Support"
    assert preds[1] == "Billing and Payments"
    assert probs.shape == (2, 3)
    assert pytest.approx(probs.sum(axis=1).tolist(), abs=1e-5) == [1.0, 1.0]


def test_reference_dataset_and_mlflow_registry():
    ref_path = settings.processed_data_dir / "reference.parquet"
    assert ref_path.exists()
    ref_df = pd.read_parquet(ref_path)
    expected_cols = {
        "char_length",
        "word_count",
        "avg_word_length",
        "uppercase_ratio",
        "digit_ratio",
        "oov_ratio",
        "priority",
        "type",
        "predicted_queue",
        "confidence",
        "actual_queue",
    }
    assert expected_cols.issubset(set(ref_df.columns))
    assert len(ref_df) > 1000

    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    client = MlflowClient(tracking_uri=settings.MLFLOW_TRACKING_URI)
    mv = client.get_model_version_by_alias("support-ticket-classifier", "champion")
    assert mv.status == "READY"
