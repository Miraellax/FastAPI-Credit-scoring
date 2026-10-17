from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic_settings import BaseSettings


class EmploymentType(Enum):
    FULLTIME = "Full_time"
    FREELANCE = "Freelance"
    UNEMPLOYED = "Unemployed"


class Settings(BaseSettings):
    base_url: str
    timeout: int
    retries_max_attempts: int
    retries_delay: int


class KafkaSettings(BaseSettings):
    kafka_bootstrap_server: str
    kafka_topics: dict[str, str]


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


# Базовый класс данных профиля с изменяемыми данными  # noqa: RUF003
# Поля используются для остальных UserData классов
# Client в БД
class UserDataEditable(BaseModel):
    age: int
    monthly_income: int  # в рублях
    employment_type: EmploymentType
    has_property: bool


class UserDataBase(UserDataEditable):
    phone: PhoneNumber

    @model_validator(mode="after")
    def validate_age_(self):  # type: ignore [no-untyped-def]
        if self.age <= 0 or self.age >= 120:
            raise ValueError("Возраст должен быть числом больше 0 и меньше 120")
        return self

    @model_validator(mode="after")
    def validate_monthly_income_(self):  # type: ignore [no-untyped-def]
        if self.monthly_income <= 0:
            raise ValueError("Ежемесячный доход должен быть положительным числом")
        return self


class UserDataCreate(UserDataBase):
    pass


class UserData(UserDataBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProductStatuses(Enum):
    OPEN = True
    CLOSED = False


# Базовый класс данных истории кредита с изменяемыми данными  # noqa: RUF003
# Поля используются для остальных History классов
class HistoryEditable(BaseModel):
    loan_id: str  # loan_{phone}_{timestamp}
    status: ProductStatuses
    close_date: date | None

    @model_validator(mode="after")
    def validate_closed_status_(self):  # type: ignore [no-untyped-def]
        if self.status is ProductStatuses.CLOSED and self.close_date is None:
            raise ValueError("Закрытый кредит должен иметь дату закрытия")
        if self.status is ProductStatuses.OPEN and self.close_date is not None:
            raise ValueError("Открытый кредит не может иметь дату закрытия")
        return self


class HistoryBase(HistoryEditable):
    owner_id: int
    product_name: str
    amount: int
    issue_date: date
    term_days: int

    @model_validator(mode="after")
    def validate_dates_(self):  # type: ignore [no-untyped-def]
        if self.close_date is not None and self.issue_date > self.close_date:
            raise ValueError(
                "Дата закрытия кредита должна быть не раньше даты открытия"
            )
        return self

    @model_validator(mode="after")
    def validate_term_days_(self):  # type: ignore [no-untyped-def]
        if self.term_days <= 0:
            raise ValueError("Длительность кредита должна быть положительным числом")
        return self

    @model_validator(mode="after")
    def validate_amount_(self):  # type: ignore [no-untyped-def]
        if self.amount <= 0:
            raise ValueError("Сумма кредита должна быть положительным числом")
        return self


class HistoryCreate(HistoryBase):
    pass


class History(HistoryBase):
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
