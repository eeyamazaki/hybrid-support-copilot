"""Schemas Pydantic v2 da API REST — Etapa 1 (/predict) e Etapa 2 (/chat, /support).

Contrato de validação (Etapa 3):
- `ticket_text` e `question`: strings não vazias entre 5 e 1000 caracteres (retornar HTTP 422 fora disso).
"""

from typing import Literal
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    # TODO (Etapa 1 / Etapa 3): Adicionar @field_validator para rejeitar texto composto apenas por espaços em branco.
    ticket_text: str = Field(..., min_length=5, max_length=1000)
    priority: Literal["low", "medium", "high"] | None = None


class ChatRequest(BaseModel):
    # TODO (Etapa 2 / Etapa 3): Adicionar @field_validator para rejeitar pergunta vazia/espaços.
    question: str = Field(..., min_length=5, max_length=1000)


# TODO (Etapa 1 / Etapa 2): Definir PredictResponse, SourceChunk, ChatResponse, SupportRequest, SupportResponse e HealthResponse.
