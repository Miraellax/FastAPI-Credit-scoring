from .api.products.storage.models import Product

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
    """
    Получение списка продуктов pioneer клиента.

    Returns:
        list[Product]: Список продуктов.
    """
    return products_pioneer


def get_db_products_repeater_connection() -> list[Product]:
    """
    Получение списка продуктов repeater клиента.

    Returns:
        list[Product]: Список продуктов.
    """
    return products_repeater
