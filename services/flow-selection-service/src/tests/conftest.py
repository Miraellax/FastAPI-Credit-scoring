import pytest
from fastapi.testclient import TestClient

from app.api.products.models import Client, Product
from app.service import app


@pytest.fixture(scope="function")
def mock_client_db() -> list[Client]:
    return [Client(id=0, phone_number="71234567890")]


@pytest.fixture
def mock_pioneer_product_db() -> list[Product]:
    return [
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


@pytest.fixture
def mock_repeater_product_db() -> list[Product]:
    return [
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


@pytest.fixture
def test_client() -> TestClient:
    return TestClient(app)
