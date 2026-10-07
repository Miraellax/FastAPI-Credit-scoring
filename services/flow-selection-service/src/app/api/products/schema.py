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


class Product(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PhoneNumber(BaseModel):
    phone_number: str

    @model_validator(mode="after")
    def validate_number_(self):  # type: ignore [no-untyped-def]
        if not self.phone_number.isdigit():
            raise ValueError("Номер должен состоять только из цифр")
        if len(self.phone_number) != 11:
            raise ValueError("Номер должен состоять из 11 цифр")
        if self.phone_number[0] != "7":
            raise ValueError('Номер должен начинаться на "7"')
        return self


class ClientBase(BaseModel):
    phone_number: str


class ClientCreate(ClientBase):
    pass


class Client(ClientBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class FlowSelectionResult(BaseModel):
    flow_type: FlowType
    available_products: list[Product]


class FlowSelectionRequest(BaseModel):
    phone_number: PhoneNumber
