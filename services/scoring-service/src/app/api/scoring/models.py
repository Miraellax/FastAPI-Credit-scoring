from datetime import date


class Client:
    def __init__(
        self,
        id: int,
        phone: str,
        age: int,
        monthly_income: int,
        employment_type: str,
        has_property: bool,
    ):
        """
        Модель профиля клиента.

        Args:
            id (int): Уникальный идентификатор.
            phone (str): Номер телефона.
            age (int): Возраст.
            monthly_income (int): Ежемесячный доход (в копейках).
            employment_type (str): Тип трудоустройства.
            has_property (bool): True - имеет недвижимость, False - не имеет.
        """
        self.id = id
        self.phone = phone
        self.age = age
        self.monthly_income = monthly_income
        self.employment_type = employment_type
        self.has_property = has_property


class Product:
    def __init__(
        self,
        id: int,
        name: str,
        max_amount: int,
        term_days: int,
        interest_rate_daily: float,
    ):
        """
        Модель кредитного продукта.

        Args:
            id (int): Уникальный идентификатор.
            name (str): Название.
            max_amount (int): Максимальная сумма кредита (в копейках).
            term_days (int): Срок кредита.
            interest_rate_daily (float): Ежедневная процентная ставка.
        """
        self.id = id
        self.name = name
        self.max_amount = max_amount
        self.term_days = term_days
        self.interest_rate_daily = interest_rate_daily


class History:
    def __init__(
        self,
        id: int,
        owner_id: int,
        product_name: str,
        amount: int,
        issue_date: date,
        term_days: int,
        status: bool,
        close_date: date | None,
    ):
        """
        Модель записи кредитной истории клиента.

        Args:
            loan_id (str): Уникальный идентификатор формата \
            "loan_{номер телефона владельца}_{временная метка выдачи}"
            owner_id (int): Идентификатор профиля владельца.
            product_name (str): Название кредитного продукта.
            amount (int): Сумма кредита.
            issue_date (date): Дата выдачи в формате "YYYY-MM-DD"
            term_days (int): Срок кредита.
            status (bool): Статус кредита.
            close_date (date | None): Дата закрытия кредита \
                (None, если кредит не закрыт).
        """
        self.id = id
        self.owner_id = owner_id
        self.product_name = product_name
        self.amount = amount
        self.issue_date = issue_date
        self.term_days = term_days
        self.status = status
        self.close_date = close_date
