from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator


class EmploymentType(Enum):
    FULLTIME = "Full_time"
    FREELANCE = "Freelance"
    UNEMPLOYED = "Unemployed"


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


# PioneerClient в БД
class UserDataBase(BaseModel):
    phone: PhoneNumber
    age: int
    monthly_income: int  # в рублях
    employment_type: EmploymentType
    has_property: bool

    @model_validator(mode="after")
    def validate_age_(self):  # type: ignore [no-untyped-def]
        if self.age < 0:
            raise ValueError("Возраст должен быть числом больше нуля")
        return self


class UserDataCreate(UserDataBase):
    pass


class UserData(UserDataBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProductStatuses(Enum):
    OPEN = True
    CLOSED = False


class HistoryBase(BaseModel):
    owner_id: int
    product_name: str
    amount: int
    issue_date: date
    term_days: int
    status: ProductStatuses  # is_open
    close_date: date | None

    @model_validator(mode="after")
    def validate_dates_(self):  # type: ignore [no-untyped-def]
        if self.close_date is not None and self.issue_date > self.close_date:
            raise ValueError(
                "Дата закрытия кредита должна быть не раньше даты открытия"
            )
        return self

    @model_validator(mode="after")
    def validate_closed_status_(self):  # type: ignore [no-untyped-def]
        if self.status is ProductStatuses.CLOSED and self.close_date is None:
            raise ValueError("Закрытый кредит должен иметь дату закрытия")
        if self.status is ProductStatuses.OPEN and self.close_date is not None:
            raise ValueError("Открытый кредит не может иметь дату закрытия")
        return self


class HistoryCreate(HistoryBase):
    pass


class History(HistoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PioneerClientScoringRequest(BaseModel):
    user_data: UserDataCreate
    products: list[Product]


class RepeaterClientScoringRequest(BaseModel):
    phone_number: PhoneNumber
    products: list[Product]


class ScoringDecisionType(Enum):
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"


class ClientScoringResult(BaseModel):
    decision: ScoringDecisionType
    product: Product | None
