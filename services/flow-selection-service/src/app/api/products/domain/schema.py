from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Настройки для подключения к сервису данных.

    Attributes:
        base_url (str): Адрес сервиса данных.
        timeout (int): Время ожидания выполнения запроса к сервису.
        retries_max_attempts (int): Максимальное количество попыток запроса.
        retries_delay (int): Время ожидания между попытками запроса.
    """

    base_url: str
    timeout: int
    retries_max_attempts: int
    retries_delay: int


class EmploymentType(Enum):
    """
    Типы занятости для профиля клиента.
    """

    FULLTIME = "Full_time"
    FREELANCE = "Freelance"
    UNEMPLOYED = "Unemployed"


class FlowType(Enum):
    """
    Типы сценариев клиента.
    """

    PIONEER = "Pioneer"
    REPEATER = "Repeater"


class ProductBase(BaseModel):
    """
    Базовый класс схемы кредитного продукта.

    Attributes:
        name (str): Название.
        max_amount (int): Максимальная сумма кредита (в копейках).
        term_days (int): Срок кредита в днях.
        interest_rate_daily (Decimal): Ежедневная процентная ставка.
    """

    name: str
    max_amount: int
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
    """
    Класс схемы кредитного продукта, содержащий id для работы с БД.

    Attributes:
        id (int): Уникальный идентификатор.
        name (str): Название.
        max_amount (int): Максимальная сумма кредита (в копейках).
        term_days (int): Срок кредита в днях.
        interest_rate_daily (Decimal): Ежедневная процентная ставка.
    """

    id: int

    model_config = ConfigDict(from_attributes=True)


class PhoneNumber(BaseModel):
    """
    Схема валидации номера телефона.

    Attributes:
        phone_number (str): Номер телефона, должен начинаться на "7" \
            и состоять из 11 цифр.

    Raises:
        ValueError: Содержит символы кроме цифр.
        ValueError: Состоит не из 11 цифр.
        ValueError: Начинается не на "7".
    """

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


class UserDataEditable(BaseModel):
    """
    Базовая схема данных профиля клиента с изменяемыми данными.

    Attributes:
        age (int): Возраст клиента (в годах).
        monthly_income (int): Ежемесячный доход (в копейках).
        employment_type (EmploymentType): Тип занятости.
        has_property (bool): True - имеет недвижимость, False - не имеет.

    Raises:
        ValueError: Возраст должен быть числом больше 0 и меньше 120.
        ValueError: Ежемесячный доход должен быть положительным числом.
    """

    age: int
    monthly_income: int
    employment_type: EmploymentType
    has_property: bool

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


class UserDataBase(UserDataEditable):
    """
    Схема данных профиля клиента с неизменяемым номером телефона.

    Attributes:
        phone (PhoneNumber): Номер телефона клиента.
        age (int): Возраст клиента (в годах).
        monthly_income (int): Ежемесячный доход (в копейках).
        employment_type (EmploymentType): Тип занятости.
        has_property (bool): True - имеет недвижимость, False - не имеет.

    Raises:
        ValueError: Возраст должен быть числом больше 0 и меньше 120.
        ValueError: Ежемесячный доход должен быть положительным числом.
    """

    phone: PhoneNumber


class UserDataCreate(UserDataBase):
    """
    Схема данных профиля клиента для сохранения в БД (без id).

    Attributes:
        phone (PhoneNumber): Номер телефона клиента.
        age (int): Возраст клиента (в годах).
        monthly_income (int): Ежемесячный доход (в копейках).
        employment_type (EmploymentType): Тип занятости.
        has_property (bool): True - имеет недвижимость, False - не имеет.

    Raises:
        ValueError: Возраст должен быть числом больше 0 и меньше 120.
        ValueError: Ежемесячный доход должен быть положительным числом.
    """


class UserData(UserDataBase):
    """
    Схема данных профиля клиента с id.

    Attributes:
        id (int): Уникальный идентификатор.
        phone (PhoneNumber): Номер телефона клиента.
        age (int): Возраст клиента (в годах).
        monthly_income (int): Ежемесячный доход (в копейках).
        employment_type (EmploymentType): Тип занятости.
        has_property (bool): True - имеет недвижимость, False - не имеет.

    Raises:
        ValueError: Возраст должен быть числом больше 0 и меньше 120.
        ValueError: Ежемесячный доход должен быть положительным числом.
    """

    id: int

    model_config = ConfigDict(from_attributes=True)


class FlowSelectionResult(BaseModel):
    """
    Схема ответа с результатом определения сценария обработки клиента \
        и списком подходящих продуктов.

    Attributes:
        flow_type (FlowType): Тип сценария обработки клиента.
        available_products (list[Product]): Продукты, доступные клиенту \
            при выбранном сценарии обработки.
    """

    flow_type: FlowType
    available_products: list[Product]


class FlowSelectionRequest(BaseModel):
    """
    Схема запроса для определения сценария обработки клиента.

    Attributes:
        phone (PhoneNumber): Номер телефона клиента.
    """

    phone: PhoneNumber
