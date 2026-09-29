import pytest

from app.service import app
from fastapi.testclient import TestClient


@pytest.fixture(scope="function")
def mock_client_db():
    return [
        {
        "id": 0,
        "phone_number": "71234567890"
        }
    ]

@pytest.fixture()
def mock_product_db():
    return [
        {
            "id": 0,
            "name": "MicroLoan",
            "max_amount": 3000000,
            "term_days": 30,
            "interest_rate_daily": "2.0"
        },
        {
            "id": 1,
            "name": "QuickMoney",
            "max_amount": 1500000,
            "term_days": 15,
            "interest_rate_daily": "2.5"
        },
        {
            "id": 2,
            "name": "ConsumerLoan",
            "max_amount": 50000000,
            "term_days": 90,
            "interest_rate_daily": "1.5"
        }
    ]

@pytest.fixture
def test_client():
    return TestClient(app)
