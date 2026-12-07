import json
import tempfile
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import seaborn as sns
from mlflow.tracking import MlflowClient
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier

from src.common.config import TECHNICAL_QUEUES, settings
from src.common.contracts import TicketDatasetSchema
from src.common.features import StringTargetWrapper, TextStatsExtractor, extract_text_features


QUEUE_CONSOLIDATION_MAP = {
    "Technical Support": "Technical Support",
    "Service Outages and Maintenance": "Technical Support",
    "Product Support": "Technical Support",
    "IT Support": "Technical Support",
    "Billing and Payments": "Billing and Payments",
    "Returns and Exchanges": "Customer Service",
    "Customer Service": "Customer Service",
    "Sales and Pre-Sales": "Customer Service",
    "Human Resources": "Customer Service",
    "General Inquiry": "Customer Service",
}

EXPERIMENT_NAME = "support-ticket-triage"
REGISTERED_MODEL_NAME = "support-ticket-classifier"


def load_and_prepare_data(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df = df[df["language"] == "en"].copy()

    df["subject"] = df["subject"].fillna("").astype(str).str.strip()
    df["body"] = df["body"].fillna("").astype(str).str.strip()
    df["ticket_text"] = (df["subject"] + ". " + df["body"]).str.strip(". ").str.strip()

    df["queue"] = df["queue"].map(QUEUE_CONSOLIDATION_MAP)
    df["priority"] = df["priority"].fillna("medium").astype(str).str.lower().str.strip()
    df["type"] = df["type"].fillna("Request").astype(str).str.strip()

    df = df.dropna(subset=["queue"])
    df = df[df["ticket_text"].str.len() >= 10].copy()
    df = df.drop_duplicates(subset=["ticket_text"]).reset_index(drop=True)

    stats_df = extract_text_features(df["ticket_text"])
    for col in stats_df.columns:
        df[col] = stats_df[col].values

    return TicketDatasetSchema.validate(df)


def build_preprocessor(max_features: int = 25000, use_svd: bool = False) -> ColumnTransformer:
    if use_svd:
        text_pipe = Pipeline(
            [
                ("tfidf", TfidfVectorizer(max_features=max_features, ngram_range=(1, 2), sublinear_tf=True)),
                ("svd", TruncatedSVD(n_components=120, random_state=42)),
            ]
        )
    else:
        text_pipe = TfidfVectorizer(
            max_features=max_features,
            ngram_range=(1, 2),
            sublinear_tf=True,
            min_df=2,
        )

    stats_pipe = Pipeline(
        [
            ("stats", TextStatsExtractor()),
            ("scaler", StandardScaler()),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("text", text_pipe, "ticket_text"),
            ("stats", stats_pipe, "ticket_text"),
        ]
    )


def build_candidate_models() -> dict[str, tuple[Pipeline, dict]]:
    return {
        "tfidf_logreg": (
            Pipeline(
                [
                    ("features", build_preprocessor(max_features=25000, use_svd=False)),
                    ("clf", LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42)),
                ]
            ),
            {"model_type": "LogisticRegression", "max_features": 25000, "C": 2.0, "class_weight": "balanced"},
        ),
        "tfidf_linearsvc": (
            Pipeline(
                [
                    ("features", build_preprocessor(max_features=25000, use_svd=False)),
                    ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced", max_iter=5000, random_state=42), cv=3)),
                ]
            ),
            {"model_type": "CalibratedLinearSVC", "max_features": 25000, "C": 0.5, "class_weight": "balanced"},
        ),
        "tfidf_svd_xgboost": (
            Pipeline(
                [
                    ("features", build_preprocessor(max_features=10000, use_svd=True)),
                    (
                        "clf",
                        StringTargetWrapper(
                            XGBClassifier(
                                n_estimators=200,
                                max_depth=6,
                                learning_rate=0.1,
                                eval_metric="mlogloss",
                                random_state=42,
                                n_jobs=-1,
                            )
                        ),
                    ),
                ]
            ),
            {"model_type": "XGBClassifier", "max_features": 10000, "svd_components": 120, "n_estimators": 200},
        ),
    }


def save_confusion_matrix(y_true, y_pred, labels: list[str], out_path: Path, title: str) -> None:
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=ax)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(title)
    plt.xticks(rotation=25, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def compute_oov_ratio(texts: pd.Series, vectorizer: TfidfVectorizer) -> np.ndarray:
    vocab = vectorizer.vocabulary_
    analyzer = vectorizer.build_analyzer()
    ratios = []
    for text in texts:
        tokens = analyzer(str(text))
        if not tokens:
            ratios.append(0.0)
        else:
            oov = sum(1 for tok in tokens if tok not in vocab)
            ratios.append(oov / len(tokens))
    return np.array(ratios, dtype=np.float64)


def extract_tfidf_from_pipeline(pipeline: Pipeline) -> TfidfVectorizer:
    text_transformer = pipeline.named_steps["features"].named_transformers_["text"]
    if isinstance(text_transformer, Pipeline):
        return text_transformer.named_steps["tfidf"]
    return text_transformer


def main() -> None:
    csv_path = settings.raw_data_dir / "customer_support_tickets.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset não encontrado em {csv_path}. Rode `python -m src.training.download_data`.")

    df = load_and_prepare_data(csv_path)
    print(f"[DATA] Tickets limpos (en): {len(df):,} linhas")
    print(df["queue"].value_counts())

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        stratify=df["queue"],
        random_state=42,
    )
    train_df = train_df.reset_index(drop=True)
    test_df = test_df.reset_index(drop=True)

    settings.processed_data_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_parquet(settings.processed_data_dir / "train.parquet", index=False)
    test_df.to_parquet(settings.processed_data_dir / "test.parquet", index=False)

    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)
    client = MlflowClient(tracking_uri=settings.MLFLOW_TRACKING_URI)

    candidates = build_candidate_models()
    labels = sorted(df["queue"].unique().tolist())

    best_name = None
    best_f1 = -1.0
    best_pipeline = None
    best_run_id = None
    results_summary = []

    X_train = train_df[["ticket_text"]]
    y_train = train_df["queue"]
    X_test = test_df[["ticket_text"]]
    y_test = test_df["queue"]

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for name, (pipeline, params) in candidates.items():
            print(f"\n[TRAIN] Executando experimento: {name}...")
            with mlflow.start_run(run_name=name) as run:
                t0 = time.perf_counter()
                pipeline.fit(X_train, y_train)
                train_seconds = time.perf_counter() - t0

                y_pred = pipeline.predict(X_test)
                acc = float(accuracy_score(y_test, y_pred))
                f1_mac = float(f1_score(y_test, y_pred, average="macro"))
                f1_w = float(f1_score(y_test, y_pred, average="weighted"))

                mlflow.log_params(params)
                mlflow.log_param("train_rows", len(train_df))
                mlflow.log_param("test_rows", len(test_df))
                mlflow.log_param("num_classes", len(labels))
                mlflow.log_metric("accuracy", acc)
                mlflow.log_metric("f1_macro", f1_mac)
                mlflow.log_metric("f1_weighted", f1_w)
                mlflow.log_metric("train_seconds", round(train_seconds, 3))

                cm_path = tmp_path / f"confusion_matrix_{name}.png"
                save_confusion_matrix(y_test, y_pred, labels, cm_path, f"Confusion Matrix - {name}")
                mlflow.log_artifact(str(cm_path), artifact_path="plots")

                report_txt = classification_report(y_test, y_pred, digits=4)
                report_path = tmp_path / f"classification_report_{name}.txt"
                report_path.write_text(report_txt, encoding="utf-8")
                mlflow.log_artifact(str(report_path), artifact_path="reports")

                mlflow.sklearn.log_model(pipeline, artifact_path="model")

                print(f"[METRICS] {name}: accuracy={acc:.4f}, f1_macro={f1_mac:.4f}, f1_weighted={f1_w:.4f}")
                results_summary.append(
                    {
                        "name": name,
                        "run_id": run.info.run_id,
                        "accuracy": round(acc, 4),
                        "f1_macro": round(f1_mac, 4),
                        "f1_weighted": round(f1_w, 4),
                        "train_seconds": round(train_seconds, 3),
                    }
                )

                if f1_mac > best_f1:
                    best_f1 = f1_mac
                    best_name = name
                    best_pipeline = pipeline
                    best_run_id = run.info.run_id

    model_uri = f"runs:/{best_run_id}/model"
    registered = mlflow.register_model(model_uri=model_uri, name=REGISTERED_MODEL_NAME)
    client.set_registered_model_alias(
        name=REGISTERED_MODEL_NAME,
        alias="champion",
        version=registered.version,
    )
    print(f"\n[REGISTRY] Registrado {REGISTERED_MODEL_NAME} v{registered.version} com alias 'champion' ({best_name})")

    settings.model_file_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, settings.model_file_path)

    metadata = {
        "champion_model": best_name,
        "mlflow_run_id": best_run_id,
        "mlflow_model_name": REGISTERED_MODEL_NAME,
        "mlflow_model_version": str(registered.version),
        "mlflow_alias": "champion",
        "classes": labels,
        "technical_queues": sorted(list(TECHNICAL_QUEUES & set(labels))),
        "queue_consolidation_map": QUEUE_CONSOLIDATION_MAP,
        "dataset_source": "Tobi-Bueck/customer-support-tickets (dataset-tickets-multi-lang-4-20k.csv, en)",
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "results": results_summary,
    }
    settings.metadata_file_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    probs = best_pipeline.predict_proba(X_test)
    preds = best_pipeline.predict(X_test)
    vectorizer = extract_tfidf_from_pipeline(best_pipeline)
    ref_df = test_df[
        ["char_length", "word_count", "avg_word_length", "uppercase_ratio", "digit_ratio", "priority", "type"]
    ].copy()
    ref_df["oov_ratio"] = compute_oov_ratio(test_df["ticket_text"], vectorizer)
    ref_df["predicted_queue"] = preds
    ref_df["confidence"] = probs.max(axis=1)
    ref_df["actual_queue"] = test_df["queue"].values

    ref_path = settings.processed_data_dir / "reference.parquet"
    ref_df.to_parquet(ref_path, index=False)
    print(f"[OK] Modelo salvo em {settings.model_file_path} e referência em {ref_path}")


if __name__ == "__main__":
    main()
