import pandera as pa
from pandera.typing import Series


class TicketDatasetSchema(pa.DataFrameModel):
    """Data contract validando os chamados limpos antes do treinamento."""

    ticket_text: Series[str] = pa.Field(
        nullable=False,
        str_length={"min_value": 5, "max_value": 10000},
    )
    queue: Series[str] = pa.Field(
        nullable=False,
        isin=["Technical Support", "Billing and Payments", "Customer Service"],
    )
    priority: Series[str] = pa.Field(nullable=False, isin=["low", "medium", "high"])
    type: Series[str] = pa.Field(nullable=False)
    char_length: Series[int] = pa.Field(ge=5, le=10000)
    word_count: Series[int] = pa.Field(ge=1)
    avg_word_length: Series[float] = pa.Field(gt=0.0)
    uppercase_ratio: Series[float] = pa.Field(ge=0.0, le=1.0)
    digit_ratio: Series[float] = pa.Field(ge=0.0, le=1.0)

    class Config:
        coerce = True
        strict = False
