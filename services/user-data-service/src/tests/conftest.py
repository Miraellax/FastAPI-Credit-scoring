import pytest
from fastapi.testclient import TestClient
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.service import app
from app.api.user_data.models import Client, History, EmploymentType

from app.api.user_data.models import base_metadata

# TEST_DATABASE_URL = "postgresql://test:test@localhost:5432/TEST"
# fixture_used = False

# engine = create_engine(TEST_DATABASE_URL)
# test_session_maker = sessionmaker(engine, autocommit=False, autoflush=False)

# def create_mock_database():
#     if database_exists(engine.url):
#         drop_database(engine.url)
#     create_database(engine.url)

# @pytest.fixture(scope="session", autouse=True)
# def setup_mock_database():
#     create_mock_database()

#     with engine.connect() as con:
#         base_metadata.metadata.create_all(bind=engine)
#         # Заполнение тестовыми данными
#         # q = add
#         # con.execute(q)
#         # con.commit()
#         pass
#     yield

#     drop_database(engine.url)

# @pytest.fixture(scope="function")
# def get_mock_db():
#     connection = engine.connect()
#     transaction = connection.begin()
#     session = test_session_maker(bind=connection)

#     yield 

#     session.close()
#     transaction.rollback()
#     connection.close()

# mock_employment_type_db = [
#     EmploymentType(id=1, employment_type="Full_time"),
#     EmploymentType(id=2, employment_type="Freelance"),
#     EmploymentType(id=3, employment_type="Unemployed"),
# ]

# mock_client_db = [
#         # Есть незакрытый кредит
#         Client(
#             id=1,
#             phone="70000000000",
#             age=28,
#             monthly_income=45000,
#             employment_type_id=1,
#             has_property=True,
#         ),
#         # Есть просроченный кредит
#         Client(
#             id=2,
#             phone="70000000001",
#             age=28,
#             monthly_income=45000,
#             employment_type_id=1,
#             has_property=True,
#         ),
#         # Есть закрытый кредит
#         Client(
#             id=3,
#             phone="70000000002",
#             age=28,
#             monthly_income=45000,
#             employment_type_id=1,
#             has_property=True,
#         ),
#         # Возраст < 18
#         Client(
#             id=4,
#             phone="70000000003",
#             age=10,
#             monthly_income=45000,
#             employment_type_id=1,
#             has_property=True,
#         ),
#     ]

# mock_history_db = [
#     History(
#         loan_id="loan_70000000000_20260927000000",
#         owner_id=1,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 27),
#         term_days=120,
#         status=True,
#         close_date=None,
#     ),
#     History(
#         loan_id="loan_70000000001_20260930000000",
#         owner_id=2,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 30),
#         term_days=120,
#         status=False,
#         close_date=date(2027, 10, 1),
#     ),
#     History(
#         loan_id="loan_70000000002_20260930000000",
#         owner_id=3,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 30),
#         term_days=120,
#         status=False,
#         close_date=date(2026, 10, 1),
#     ),
# ]

@pytest.fixture(scope="module")
def test_client():
    return TestClient(app)
