"""Pipeline RAG sobre o manual técnico + integração LLM (Gemini/OpenAI) — Etapa 2."""

from typing import Any


class LLMNotConfiguredError(Exception):
    """Lançada quando GEMINI_API_KEY / OPENAI_API_KEY não está configurada no .env (HTTP 503 na API)."""


class TechnicalRAGPipeline:
    """TODO (Etapa 2): Implementar carregamento do FAISS local, busca top-k, Guardrails e chamada ao LLM."""

    def __init__(self, llm_override: Any = None):
        self._llm_override = llm_override
        raise NotImplementedError("TODO (Etapa 2): Implementar __init__ de TechnicalRAGPipeline em src/rag/pipeline.py")

    def retrieve(self, query: str, k: int | None = None) -> list[tuple[Any, float]]:
        """TODO (Etapa 2): Buscar chunks relevantes no FAISS e aplicar sanitize_retrieved_chunks."""
        raise NotImplementedError("TODO (Etapa 2): Implementar retrieve em src/rag/pipeline.py")

    def answer(self, question: str) -> dict:
        """TODO (Etapa 2): Executar Guardrails de entrada -> mask_pii -> retrieval -> LLM -> Guardrail de saída.

        Deve retornar dict com as chaves esperadas pela API:
        - answer: str
        - sanitized_question: str
        - pii_masked: list[str]
        - guardrail_status: str ("passed")
        - sources: list[dict] (cada item com page, snippet, score)
        - model: str
        - latency_ms: float
        - tokens_used: int
        """
        raise NotImplementedError("TODO (Etapa 2): Implementar answer em src/rag/pipeline.py")
