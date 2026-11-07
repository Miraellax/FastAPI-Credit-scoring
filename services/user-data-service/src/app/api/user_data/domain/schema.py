from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator


class EmploymentType(Enum):
    """
    Типы занятости для профиля клиента.
    """

    FULLTIME = "Full_time"
    FREELANCE = "Freelance"
    UNEMPLOYED = "Unemployed"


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


class ProductStatuses(Enum):
    """
    Статусы кредитной истории.
    """

    OPEN = "open"
    CLOSED = "closed"


class HistoryEditable(BaseModel):
    """
    Базовая схема данных истории кредита с изменяемыми данными.

    Attributes:
        loan_id (str): Уникальный идентификатор формата \
            "loan_{номер телефона владельца}_{временная метка выдачи}"
        status: (ProductStatuses): Статус кредита.
        close_date (date | None): Дата закрытия кредита в формате "YYYY-MM-DD"\
            (None, если кредит не закрыт).
    Raises:
        ValueError: Закрытый кредит должен иметь дату закрытия.
        ValueError: Открытый кредит не может иметь дату закрытия.
    """

    loan_id: str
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
    """
    Cхема данных истории кредита с изменяемыми и не изменяемыми данными.

    Attributes:
        loan_id (str): Уникальный идентификатор формата \
        "loan_{номер телефона владельца}_{временная метка выдачи}"
        status: (ProductStatuses): Статус кредита.
        close_date (date | None): Дата закрытия кредита в формате "YYYY-MM-DD"\
            (None, если кредит не закрыт).
        owner_id (int): Идентификатор профиля владельца.
        product_name (str): Название кредитного продукта.
        amount (int): Сумма кредита.
        issue_date (date): Дата выдачи в формате "YYYY-MM-DD"
        term_days (int): Срок кредита.

    Raises:
        ValueError: Закрытый кредит должен иметь дату закрытия.
        ValueError: Открытый кредит не может иметь дату закрытия.
        ValueError: Дата закрытия кредита должна быть не раньше даты открытия.
        ValueError: Длительность кредита должна быть положительным числом.
        ValueError: Сумма кредита должна быть положительным числом.
    """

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
    """
    Cхема данных истории кредита для сохранения в БД.

    Attributes:
        loan_id (str): Уникальный идентификатор формата \
        "loan_{номер телефона владельца}_{временная метка выдачи}"
        status: (ProductStatuses): Статус кредита.
        close_date (date | None): Дата закрытия кредита в формате "YYYY-MM-DD"\
            (None, если кредит не закрыт).
        owner_id (int): Идентификатор профиля владельца.
        product_name (str): Название кредитного продукта.
        amount (int): Сумма кредита.
        issue_date (date): Дата выдачи в формате "YYYY-MM-DD"
        term_days (int): Срок кредита.

    Raises:
        ValueError: Закрытый кредит должен иметь дату закрытия.
        ValueError: Открытый кредит не может иметь дату закрытия.
        ValueError: Дата закрытия кредита должна быть не раньше даты открытия.
        ValueError: Длительность кредита должна быть положительным числом.
        ValueError: Сумма кредита должна быть положительным числом.
    """


class History(HistoryBase):
    """
    Cхема данных истории кредита.

    Attributes:
        loan_id (str): Уникальный идентификатор формата \
        "loan_{номер телефона владельца}_{временная метка выдачи}"
        status: (ProductStatuses): Статус кредита.
        close_date (date | None): Дата закрытия кредита в формате "YYYY-MM-DD"\
            (None, если кредит не закрыт).
        owner_id (int): Идентификатор профиля владельца.
        product_name (str): Название кредитного продукта.
        amount (int): Сумма кредита.
        issue_date (date): Дата выдачи в формате "YYYY-MM-DD"
        term_days (int): Срок кредита.

    Raises:
        ValueError: Закрытый кредит должен иметь дату закрытия.
        ValueError: Открытый кредит не может иметь дату закрытия.
        ValueError: Дата закрытия кредита должна быть не раньше даты открытия.
        ValueError: Длительность кредита должна быть положительным числом.
        ValueError: Сумма кредита должна быть положительным числом.
    """

    model_config = ConfigDict(from_attributes=True)


class GetUserDataResult(BaseModel):
    """
    Схема ответа на запрос получения данных клиента.

    Attributes:
        client (UserData): Данные профиля клиента.
        history (list[History]): Список кредитной истории клиента.
    """

    client: UserData
    history: list[History]


class PutUserDataRequest(BaseModel):
    """
    Схема запроса на создание или редактирование профиля клиента \
        и его кредитной истории.

    Attributes:
        phone (PhoneNumber): Номер телефона клиента.
        profile (UserDataEditable | None = None): Данные профиля клиента \
            для создания/редактирования.
        loan_entry (History | HistoryEditable | None = None): Данные записи \
            кредитной истории для создания/редактирования.
    Raises:
        ValueError: Должно присутствовать хотя бы одно или оба поля: \
                             profile, loan_entry.
    """

    phone: PhoneNumber
    profile: UserDataEditable | None = None
    loan_entry: History | HistoryEditable | None = None

    @model_validator(mode="after")
    def validate_profile_and_history_(self):  # type: ignore [no-untyped-def]
        if self.profile is None and self.loan_entry is None:
            raise ValueError(
                "Должно присутствовать хотя бы одно или оба поля: \
                             profile, loan_entry"
            )
        return self


class PutUserDataResponse(BaseModel):
    """
    Схема ответа при создании или обновлении профиля и/или кредитной истории клиента.

    Attributes:
        profile (UserData | None): Обновленный/созданный профиль клиента.
        history (History | None): Обновленная/созданная запись кредитной \
            истории клиента.
    """

    profile: UserData | None
    history: History | None
