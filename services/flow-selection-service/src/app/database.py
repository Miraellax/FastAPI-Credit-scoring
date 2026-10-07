from .api.products.models import Client, Product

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


clients = [Client(id=0, phone_number="71234567890")]


def get_db_clients_connection() -> list[Client]:
    return clients
