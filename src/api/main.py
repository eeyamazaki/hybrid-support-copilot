"""Aplicação FastAPI do Copilot de Suporte Híbrido — Responsabilidade: P3.

Endpoints obrigatórios (P3):
- GET  /health  -> status dos artefatos carregados
- POST /predict -> carrega models/champion_model.joblib (P1) e classifica a fila do ticket
- POST /chat    -> aciona TechnicalRAGPipeline + Guardrails (P2); retorna HTTP 400 se GuardrailViolationError
- POST /support -> triagem clássica (P1) + RAG (P2) apenas quando `requires_technical_rag=True`
"""

from fastapi import FastAPI

app = FastAPI(
    title="Hybrid Support Copilot API",
    version="0.1.0",
)


@app.get("/health", tags=["Observability"])
def health() -> dict:
    # TODO (P3): Verificar carregamento real de champion_model.joblib e vectorstore FAISS no lifespan.
    return {"status": "scaffold", "message": "TODO (P3): Implementar lifespan e endpoints /predict, /chat, /support"}


# TODO (P3): Implementar exception_handler para GuardrailViolationError (HTTP 400) e LLMNotConfiguredError (HTTP 503).
# TODO (P3): Implementar endpoints POST /predict, POST /chat e POST /support com logs sanitizados (LGPD).
