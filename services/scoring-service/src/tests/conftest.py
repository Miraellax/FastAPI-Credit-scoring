import pytest
from fastapi.testclient import TestClient
from datetime import date

from src.app.service import app
from src.app.api.scoring.domain.schema import Settings, EmploymentType, ProductStatuses
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.scoring.storage.models import Client, History, Product
from src.app.api.scoring.domain.schema import KafkaSettings


@pytest.fixture(scope="function")
def mock_repeater_client_db():
    return [
        # Есть незакрытый кредит - отказ
        Client(
            id=0,
            phone="70000000000",
            age=28,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
        # Есть просроченный кредит - отказ
        Client(
            id=1,
            phone="70000000001",
            age=28,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
        # Есть закрытый кредит - успех
        Client(
            id=2,
            phone="70000000002",
            age=28,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
        # Возраст < 18
        Client(
            id=3,
            phone="70000000003",
            age=10,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
    ]


@pytest.fixture(scope="function")
def mock_history_db():
    return [
        History(
            id=0,
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status="open",
            close_date=None,
        ),
        History(
            id=1,
            owner_id=1,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status="closed",
            close_date=date(2027, 10, 1),
        ),
        History(
            id=2,
            owner_id=2,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status="closed",
            close_date=date(2026, 10, 1),
        ),
    ]


@pytest.fixture(scope="function")
def mock_pioneer_product_db():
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


@pytest.fixture(scope="function")
def mock_repeater_product_db():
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


@pytest.fixture(scope="module")
def get_mock_settings():
    return Settings(base_url="", timeout=0, retries_max_attempts=0, retries_delay=0)


@pytest.fixture(scope="module")
def get_mock_kafka_settings():
    return KafkaSettings(bootstrap_server="", topic="scoring_results")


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
def get_mock_history_create():
    return HistoryCreateSchema(
        loan_id="loan_0_0",
        status=ProductStatuses.OPEN,
        close_date=None,
        issue_date=date(2026, 10, 10),
        owner_id=0,
        term_days=120,
        product_name="PrimeCredit",
        amount=100000,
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
                "status": "open",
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
def test_client():
    return TestClient(app)
