class Client:
    def __init__(self, id: int, phone_number: str):
        self.id = id
        self.phone_number = phone_number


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
