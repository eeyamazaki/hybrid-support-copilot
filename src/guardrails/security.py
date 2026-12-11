"""Contrato da camada de Guardrails & Privacy by Design (LGPD) — Etapa 2.

Referências das aulas:
- Aula 5 (Segurança, Guardrails e Boas Práticas): defesa contra prompt injection direta/indireta e jailbreak (DAN).
- Aula 6 (Governança de Dados e LGPD): detecção e mascaramento de PII (CPF, e-mail, telefone, cartão) antes do LLM/logs.
"""

from typing import Iterable


class GuardrailViolationError(Exception):
    """Exceção lançada quando uma entrada ou documento viola políticas de segurança (HTTP 400 na API)."""

    def __init__(self, rule: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.rule = rule
        self.message = message
        self.details = details or {}


def mask_pii(text: str) -> tuple[str, list[str]]:
    """TODO (Etapa 2): Detectar e mascarar PII (CPF válido, CNPJ, e-mail, telefone, cartão via Luhn).

    Retorna:
        (texto_mascarado, lista_de_entidades_detectadas)
    """
    raise NotImplementedError("TODO (Etapa 2): Implementar mask_pii em src/guardrails/security.py")


def validate_input_guardrails(text: str) -> dict:
    """TODO (Etapa 2): Validar prompt do usuário contra prompt injection, jailbreak (ex.: DAN) e tópicos proibidos.

    Deve lançar GuardrailViolationError em caso de violação, ou retornar {"status": "passed"}.
    """
    raise NotImplementedError("TODO (Etapa 2): Implementar validate_input_guardrails em src/guardrails/security.py")


def sanitize_retrieved_chunks(documents: Iterable) -> list:
    """TODO (Etapa 2): Filtrar chunks recuperados do PDF contra prompt injection indireta."""
    raise NotImplementedError("TODO (Etapa 2): Implementar sanitize_retrieved_chunks em src/guardrails/security.py")


def validate_output_guardrails(answer: str) -> tuple[str, list[str]]:
    """TODO (Etapa 2): Garantir que a resposta do LLM não vaze PII."""
    raise NotImplementedError("TODO (Etapa 2): Implementar validate_output_guardrails em src/guardrails/security.py")
