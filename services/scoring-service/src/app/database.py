from datetime import date

from .api.scoring.models import Client, History, Product

products_pioneer = [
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


products_repeater = [
    Product(
        id=0,
        name="LoyaltyLoan",
        max_amount=50000,
        term_days=60,
        interest_rate_daily=1.8,
    ),
    Product(
        id=1,
        name="AdvantagePlus",
        max_amount=120000,
        term_days=90,
        interest_rate_daily=1.6,
    ),
    Product(
        id=2,
        name="PrimeCredit",
        max_amount=150000,
        term_days=120,
        interest_rate_daily=1.4,
    ),
]


def get_db_products_pioneer_connection() -> list[Product]:
    return products_pioneer


def get_db_products_repeater_connection() -> list[Product]:
    return products_repeater


clients = [
    Client(
        id=0,
        phone="79123456789",
        age=28,
        monthly_income=45000,
        employment_type="Full_time",
        has_property=True,
    ),
    Client(
        id=1,
        phone="70000000000",
        age=28,
        monthly_income=45000,
        employment_type="Full_time",
        has_property=True,
    ),
    # LoyaltyLoan
    Client(
        id=4,
        phone="70000000004",
        age=18,
        monthly_income=50000,
        employment_type="Freelance",
        has_property=True,
    ),
    # AdvantagePlus
    Client(
        id=5,
        phone="70000000005",
        age=18,
        monthly_income=50000,
        employment_type="Full_time",
        has_property=True,
    ),
    # PrimeCredit
    Client(
        id=6,
        phone="70000000006",
        age=26,
        monthly_income=50000,
        employment_type="Full_time",
        has_property=True,
    ),
]


def get_db_clients_connection() -> list[Client]:
    return clients


histories = [
    History(
        id=0,
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=120,
        status=True,
        close_date=None,
    ),
    History(
        id=1,
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 30),
        term_days=120,
        status=False,
        close_date=date(2026, 10, 1),
    ),
    History(
        id=2,
        owner_id=1,
        product_name="LoyaltyLoan",
        amount=1200,
        issue_date=date(2023, 9, 30),
        term_days=100,
        status=False,
        close_date=date(2023, 10, 1),
    ),
]


def get_db_histories_connection() -> list[History]:
    return histories
