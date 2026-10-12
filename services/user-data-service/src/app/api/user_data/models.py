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


class History:
    def __init__(
        self,
        loan_id: str,
        owner_id: int,
        product_name: str,
        amount: int,
        issue_date: date,
        term_days: int,
        status: bool,
        close_date: date | None,
    ):
        self.loan_id = loan_id
        self.owner_id = owner_id
        self.product_name = product_name
        self.amount = amount
        self.issue_date = issue_date
        self.term_days = term_days
        self.status = status
        self.close_date = close_date
