from collections.abc import Sequence
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator


class FlowType(Enum):
    PIONEER = "Pioneer"
    REPEATER = "Repeater"


class ProductBase(BaseModel):
    name: str
    max_amount: int  # в копейках
    term_days: int
    interest_rate_daily: Decimal

    @model_validator(mode="after")
    def validate_term_days_(self):  # type: ignore [no-untyped-def]
        if self.term_days <= 0:
            raise ValueError("Длительность кредита должна быть положительным числом")
        return self

    @model_validator(mode="after")
    def validate_amount_(self):  # type: ignore [no-untyped-def]
        if self.max_amount <= 0:
            raise ValueError("Сумма кредита должна быть положительным числом")
        return self


class Product(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class GetProductsResult(BaseModel):
    products: Sequence[Product]
