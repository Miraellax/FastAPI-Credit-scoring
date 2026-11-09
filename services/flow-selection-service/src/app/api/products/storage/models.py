class Client:
    """
    Модель профиля клиента.

    Attributes:
        id (int): Уникальный идентификатор.
        phone (str): Номер телефона.
        age (int): Возраст.
        monthly_income (int): Ежемесячный доход (в копейках).
        employment_type (str): Тип трудоустройства.
        has_property (bool): True - имеет недвижимость, False - не имеет.
    """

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
        Инициализация модели.

        Args:
            id (int): Уникальный идентификатор.
            phone (str): Номер телефона.
            age (int): Возраст.
            monthly_income (int): Ежемесячный доход (в копейках).
            employment_type (str): Тип занятости.
            has_property (bool): True - имеет недвижимость, False - не имеет.
        """
        self.id = id
        self.phone = phone
        self.age = age
        self.monthly_income = monthly_income
        self.employment_type = employment_type
        self.has_property = has_property


class Product:
    """
    Модель кредитного продукта.

    Attributes:
        id (int): Уникальный идентификатор.
        name (str): Название.
        max_amount (int): Максимальная сумма кредита (в копейках).
        term_days (int): Срок кредита.
        interest_rate_daily (float): Ежедневная процентная ставка.
    """

    def __init__(
        self,
        id: int,
        name: str,
        max_amount: int,
        term_days: int,
        interest_rate_daily: float,
    ):
        """
        Инициализация модели.

        Args:
            id (int): Уникальный идентификатор.
            name (str): Название.
            max_amount (int): Максимальная сумма кредита (в копейках).
            term_days (int): Срок кредита в днях.
            interest_rate_daily (float): Ежедневная процентная ставка.
        """
        self.id = id
        self.name = name
        self.max_amount = max_amount
        self.term_days = term_days
        self.interest_rate_daily = interest_rate_daily
