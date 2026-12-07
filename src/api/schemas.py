"""Schemas Pydantic v2 da API REST — Responsabilidade: P3.

Contrato acordado com o time:
- `ticket_text` e `question`: strings não vazias entre 5 e 1000 caracteres (retornar HTTP 422 fora disso).
"""

from typing import Literal
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    # TODO (P3): Adicionar @field_validator para rejeitar texto composto apenas por espaços em branco.
    ticket_text: str = Field(..., min_length=5, max_length=1000)
    priority: Literal["low", "medium", "high"] | None = None


class ChatRequest(BaseModel):
    # TODO (P3): Adicionar @field_validator para rejeitar pergunta vazia/espaços.
    question: str = Field(..., min_length=5, max_length=1000)


# TODO (P3): Definir PredictResponse, SourceChunk, ChatResponse, SupportRequest, SupportResponse e HealthResponse.
