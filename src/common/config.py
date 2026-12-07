from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Regra de negócio travada entre P1, P2 e P3: apenas esta fila aciona o RAG.
TECHNICAL_QUEUES: set[str] = {"Technical Support"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    LLM_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    MLFLOW_TRACKING_URI: str = f"sqlite:///{(PROJECT_ROOT / 'mlflow.db').as_posix()}"
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    VECTORSTORE_DIR: str = "data/vectorstore/faiss_index"
    MODEL_PATH: str = "models/champion_model.joblib"
    MODEL_METADATA_PATH: str = "models/model_metadata.json"

    RAG_TOP_K: int = 4
    MAX_OUTPUT_TOKENS: int = 512

    @property
    def vectorstore_path(self) -> Path:
        p = Path(self.VECTORSTORE_DIR)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def model_file_path(self) -> Path:
        p = Path(self.MODEL_PATH)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def metadata_file_path(self) -> Path:
        p = Path(self.MODEL_METADATA_PATH)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def raw_data_dir(self) -> Path:
        return PROJECT_ROOT / "data" / "raw"

    @property
    def processed_data_dir(self) -> Path:
        return PROJECT_ROOT / "data" / "processed"

    @property
    def reports_dir(self) -> Path:
        return PROJECT_ROOT / "reports"


settings = Settings()
