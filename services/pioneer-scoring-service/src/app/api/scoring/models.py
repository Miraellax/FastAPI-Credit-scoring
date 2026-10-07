class PioneerClient:
    def __init__(
        self,
        id: int,
        phone: str,
        age: int,
        monthly_income: int,
        employment_type: str,
        has_property: bool,
    ):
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
        self.id = id
        self.name = name
        self.max_amount = max_amount
        self.term_days = term_days
        self.interest_rate_daily = interest_rate_daily
