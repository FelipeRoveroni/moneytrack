from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.transaction import TransactionType


class TransactionCreate(BaseModel):
    description: str = Field(min_length=2, max_length=160)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    type: TransactionType
    occurred_on: date
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 2:
            raise ValueError("A descrição deve possuir ao menos dois caracteres.")
        return normalized


class TransactionResponse(TransactionCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
