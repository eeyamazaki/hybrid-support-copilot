"""Aplicação FastAPI do Copilot de Suporte Híbrido — Etapa 1 (/health, /predict) e Etapa 2 (/chat, /support).

Endpoints obrigatórios:
- GET  /health  -> status dos artefatos carregados (Etapa 1)
- POST /predict -> carrega models/champion_model.joblib e classifica a fila do ticket (Etapa 1)
- POST /chat    -> aciona TechnicalRAGPipeline + Guardrails; retorna HTTP 400 se GuardrailViolationError (Etapa 2)
- POST /support -> triagem clássica + RAG apenas quando `requires_technical_rag=True` (Etapa 2)
"""

from fastapi import FastAPI

app = FastAPI(
    title="Hybrid Support Copilot API",
    version="0.1.0",
)


@app.get("/health", tags=["Observability"])
def health() -> dict:
    # TODO (Etapa 1): Verificar carregamento real de champion_model.joblib (e vectorstore FAISS na Etapa 2) no lifespan.
    return {"status": "scaffold", "message": "TODO: Implementar lifespan e endpoints /predict, /chat, /support"}


# TODO (Etapa 2): Implementar exception_handler para GuardrailViolationError (HTTP 400) e LLMNotConfiguredError (HTTP 503).
# TODO (Etapa 1 / Etapa 2): Implementar endpoints POST /predict, POST /chat e POST /support com logs sanitizados (LGPD).
