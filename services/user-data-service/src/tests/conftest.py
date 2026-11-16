import pytest
from fastapi.testclient import TestClient
from datetime import date

from src.app.service import app
from src.app.api.user_data.storage.models import Client, History


@pytest.fixture(scope="function")
def mock_client_db():
    return [
        # Есть незакрытый кредит
        Client(
            id=0,
            phone="70000000000",
            age=28,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
        # Есть просроченный кредит
        Client(
            id=1,
            phone="70000000001",
            age=28,
            monthly_income=45000,
            employment_type="Full_time",
            has_property=True,
        ),
        # Есть закрытый кредит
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
            loan_id="loan_70000000000_20260927000000",
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status="open",
            close_date=None,
        ),
        History(
            loan_id="loan_70000000001_20260930000000",
            owner_id=1,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status="closed",
            close_date=date(2027, 10, 1),
        ),
        History(
            loan_id="loan_70000000002_20260930000000",
            owner_id=2,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status="closed",
            close_date=date(2026, 10, 1),
        ),
    ]


@pytest.fixture(scope="module")
def test_client():
    return TestClient(app)
