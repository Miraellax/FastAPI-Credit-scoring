from .api.scoring.models import PioneerClient, Product

products = [
    Product(
        id=0,
        name="MicroLoan",
        max_amount=3000000,
        term_days=30,
        interest_rate_daily=2.0,
    ),
    Product(
        id=1,
        name="QuickMoney",
        max_amount=1500000,
        term_days=15,
        interest_rate_daily=2.5,
    ),
    Product(
        id=2,
        name="ConsumerLoan",
        max_amount=50000000,
        term_days=90,
        interest_rate_daily=1.5,
    ),
]


def get_db_products_connection() -> list[Product]:
    return products


pioneer_clients = [
    PioneerClient(
        id=0,
        phone="79123456789",
        age=28,
        monthly_income=45000,
        employment_type="Full_time",
        has_property=True,
    )
]


def get_db_pioneer_clients_connection() -> list[PioneerClient]:
    return pioneer_clients
