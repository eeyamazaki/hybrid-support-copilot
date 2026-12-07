# Guia de Contribuição — Divisão da Equipe (`hybrid-support-copilot`)

Este repositório foi estruturado para que **4 integrantes** trabalhem em paralelo sem conflitos no Git, seguindo contratos de interface pré-definidos.

---

## 1. Setup Inicial (Para todos os integrantes)

```powershell
# 1. Criar ambiente virtual Python 3.11 com uv
uv venv --python 3.11 .venv

# 2. Instalar dependências travadas
uv pip install --python .venv\Scripts\python.exe -r requirements.txt

# 3. Configurar variáveis locais (NUNCA commitar o .env!)
Copy-Item .env.example .env

# 4. Baixar dataset público + manual PDF do roteador
.venv\Scripts\python.exe -m src.training.download_data
```

---

## 2. Mapa de Branches e Responsabilidades

| Integrante | Branch | Arquivos sob sua responsabilidade | Não mexer |
|---|---|---|---|
| **P1 — Dados & ML Clássico** | `feat/p1-data-and-modeling` | `notebooks/*.ipynb`, `src/common/contracts.py`, `src/common/features.py`, `src/training/download_data.py`, `src/training/train.py`, `models/` | `src/rag/`, `src/guardrails/`, `src/api/`, `src/monitoring/` |
| **P2 — RAG & Guardrails** | `feat/p2-rag-guardrails` | `src/guardrails/security.py`, `src/rag/ingest.py`, `src/rag/pipeline.py`, `tests/test_rag_guardrails.py` | `src/training/`, `src/api/`, `src/monitoring/` |
| **P3 — API, Integração & Drift** | `feat/p3-api-drift` | `src/api/schemas.py`, `src/api/main.py`, `src/monitoring/drift_report.py`, `reports/data_drift_report.html`, `tests/test_api_drift.py` | `src/training/`, `src/rag/`, `src/guardrails/` |
| **P4 — Docker, Cloud, LGPD & Vídeo** | `feat/p4-docker-docs` | `Dockerfile`, `docker-compose.yml`, `README.md` (seções Cloud, LGPD, Model Card e Roteiro STAR) | `src/` |

---

## 3. Contratos Travados entre as Frentes

### O que a P1 entrega para P3 (e P4)
- **3 classes finais de triagem:** `Technical Support`, `Billing and Payments`, `Customer Service`.
- **Regra de negócio:** apenas `Technical Support` aciona o pipeline RAG (`TECHNICAL_QUEUES` em `src/common/config.py`).
- **Artefatos gerados por `python -m src.training.train`:**
  - `models/champion_model.joblib` (pipeline scikit-learn com `.predict()` e `.predict_proba()`)
  - `models/model_metadata.json` (métricas, versão e lista `technical_queues`)
  - `data/processed/reference.parquet` (base de referência para o Evidently AI)
  - `mlflow.db` (experimento `support-ticket-triage` + alias `champion` no Model Registry)

### O que a P2 entrega para P3
- `src/guardrails/security.py`:
  - `GuardrailViolationError(rule, message, details)`
  - `mask_pii(text: str) -> tuple[str, list[str]]`
  - `validate_input_guardrails(text: str) -> dict`
  - `sanitize_retrieved_chunks(documents) -> list`
  - `validate_output_guardrails(answer: str) -> tuple[str, list[str]]`
- `src/rag/ingest.py`:
  - `build_vectorstore() -> int` (gera `data/vectorstore/faiss_index/`)
- `src/rag/pipeline.py`:
  - `LLMNotConfiguredError`
  - `TechnicalRAGPipeline(llm_override=None).answer(question: str) -> dict` retornando:
    `answer`, `sanitized_question`, `pii_masked`, `guardrail_status`, `sources`, `model`, `latency_ms`, `tokens_used`.

### O que a P3 entrega para P4
- Endpoints FastAPI funcionando na porta `8000`: `GET /health`, `POST /predict`, `POST /chat`, `POST /support`.
- Validação Pydantic: `5 <= len(texto.strip()) <= 1000` (HTTP `422` fora da faixa).
- Guardrail bloqueando ataques com HTTP `400`.
- Relatório `reports/data_drift_report.html` gerado via Evidently AI (`DataDriftPreset`).

---

## 4. Checklist de Pronto (Definition of Done)
- **P1:** Notebooks `01_eda` a `04_modeling` executados + `train.py` registrando 3 modelos no MLflow + alias `champion` + `pytest` da P1 verde.
- **P2:** `python -m src.rag.ingest` criando índice FAISS + `TechnicalRAGPipeline` respondendo com citações do PDF + bloqueio de *prompt injection* e mascaramento de CPF/e-mail/telefone testados.
- **P3:** Swagger `/docs` testado + `python -m src.monitoring.drift_report` gerando `reports/data_drift_report.html` com `dataset_drift: true` + `pytest` de API/Drift verde.
- **P4:** `docker compose up --build` subindo API + MLflow sem segredos na imagem + `README.md` completo + Vídeo Pitch (5 min — STAR) gravado.
