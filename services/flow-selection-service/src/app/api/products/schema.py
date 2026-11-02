from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic_settings import BaseSettings


class DataServiceSettings(BaseSettings):
    base_url: str
    timeout: int
    retries_max_attempts: int
    retries_delay: int


class RedisSettings(BaseSettings):
    port: int
    host: str
    password: str
    cache_ttl: int
    timeout: int
    retries_max_attempts: int
    retries_delay: int
    key_prefix: str


class EmploymentType(Enum):
    FULLTIME = "Full_time"
    FREELANCE = "Freelance"
    UNEMPLOYED = "Unemployed"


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


class FlowSelectionResult(BaseModel):
    flow_type: FlowType
    available_products: list[Product]


class FlowSelectionRequest(BaseModel):
    client: UserDataCreate
