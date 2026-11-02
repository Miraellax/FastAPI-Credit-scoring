import pytest
import json
from fakeredis import FakeAsyncRedis
from fastapi.testclient import TestClient

from app.api.products.models import Product
from app.service import app
from app.api.products.schema import DataServiceSettings, EmploymentType, RedisSettings
from app.api.products.schema import UserDataCreate as UserDataCreateSchema
from app.api.products.schema import PhoneNumber as PhoneNumberSchema


@pytest.fixture
def mock_repeater_product_db_response() -> str:
    return """{"products": [{"name": "LoyaltyLoan", "max_amount": 50000, "term_days": 60, "interest_rate_daily": "1.8", "id": 4}, {"name": "AdvantagePlus", "max_amount": 120000, "term_days": 90, "interest_rate_daily": "1.6", "id": 5}, {"name": "PrimeCredit", "max_amount": 150000, "term_days": 120, "interest_rate_daily": "1.4", "id": 6}]}"""


@pytest.fixture
def mock_pioneer_product_db_response() -> str:
    return """{"products": [{"name": "MicroLoan", "max_amount": 3000000, "term_days": 30, "interest_rate_daily": "2.0", "id": 1}, {"name": "QuickMoney", "max_amount": 1500000, "term_days": 15, "interest_rate_daily": "2.5", "id": 2}, {"name": "ConsumerLoan", "max_amount": 50000000, "term_days": 90, "interest_rate_daily": "1.5", "id": 3}]}"""


@pytest.fixture
def mock_repeater_product_redis_response() -> str:
    return """[{"name": "LoyaltyLoan", "max_amount": 50000, "term_days": 60, "interest_rate_daily": "1.8", "id": 4}, {"name": "AdvantagePlus", "max_amount": 120000, "term_days": 90, "interest_rate_daily": "1.6", "id": 5}, {"name": "PrimeCredit", "max_amount": 150000, "term_days": 120, "interest_rate_daily": "1.4", "id": 6}]"""


@pytest.fixture
def mock_pioneer_product_redis_response() -> str:
    return """[{"name": "MicroLoan", "max_amount": 3000000, "term_days": 30, "interest_rate_daily": "2.0", "id": 1}, {"name": "QuickMoney", "max_amount": 1500000, "term_days": 15, "interest_rate_daily": "2.5", "id": 2}, {"name": "ConsumerLoan", "max_amount": 50000000, "term_days": 90, "interest_rate_daily": "1.5", "id": 3}]"""


@pytest.fixture(scope="module")
def get_mock_data_service_settings():
    return DataServiceSettings(
        base_url="", timeout=0, retries_max_attempts=0, retries_delay=0
    )


@pytest.fixture(scope="module")
def get_mock_redis_settings():
    return RedisSettings(
        port=0,
        host="",
        password="",
        cache_ttl=0,
        timeout=2,
        retries_delay=1,
        retries_max_attempts=1,
        key_prefix=""
    )


@pytest.fixture(scope="module")
def get_mock_user_data_create():
    return UserDataCreateSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
        phone=PhoneNumberSchema(phone_number="70123456789"),
    )


@pytest.fixture(scope="module")
def mock_get_user_data_response():
    return {
        "client": {
            "age": 20,
            "monthly_income": 100,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70000000000"},
            "id": 0,
        },
        "history": [
            {
                "loan_id": "string",
                "status": True,
                "close_date": None,
                "owner_id": 0,
                "product_name": "string",
                "amount": 100,
                "issue_date": "2026-10-15",
                "term_days": 100,
            }
        ],
    }


@pytest.fixture(scope="module")
def test_client() -> TestClient:
    return TestClient(app)
