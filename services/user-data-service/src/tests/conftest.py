from httpx2 import ASGITransport, AsyncClient
import pytest
import pytest_asyncio
import os
from fastapi.testclient import TestClient
from datetime import date
from sqlalchemy import create_engine, insert
from sqlalchemy.orm import sessionmaker, close_all_sessions
from sqlalchemy_utils import create_database, drop_database, database_exists # type: ignore[import-untyped]
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.service import app
from app.api.user_data.models import Client, History, EmploymentType

from app.api.user_data.models import base_metadata

if (host := os.getenv("POSTGRES_HOST")) is None:
    host = "localhost"

TEST_DATABASE_URL = f"postgresql+asyncpg://test:test@{host}:5432/test"
SYNC_TEST_DATABASE_URL = f"postgresql://test:test@{host}:5432/test"

engine = create_engine(TEST_DATABASE_URL)
test_session_maker = sessionmaker(engine, autocommit=False, autoflush=False)

fixture_used = False

@pytest_asyncio.fixture(scope="session")
async def create_and_delete_database():
    global fixture_used
    if fixture_used:
        yield
        return
    
    if database_exists(SYNC_TEST_DATABASE_URL):
        drop_database(SYNC_TEST_DATABASE_URL)
    create_database(SYNC_TEST_DATABASE_URL)

    test_engine = create_async_engine(TEST_DATABASE_URL)
    mock_session = async_sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    # Добавление тестовых данных
    async with test_engine.begin() as conn:
        await conn.run_sync(base_metadata.drop_all)
        await conn.run_sync(base_metadata.create_all)
    async with mock_session() as s:
        for mock_db in [mock_employment_type_db, mock_client_db, mock_history_db]:
            s.add_all(mock_db)
            await s.commit()

    fixture_used = True

    yield

    await test_engine.dispose()
    drop_database(SYNC_TEST_DATABASE_URL)


@pytest_asyncio.fixture(scope="function")
async def get_mock_db():
    test_engine = create_async_engine(TEST_DATABASE_URL)
    mock_session = async_sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    async with mock_session() as session:
        yield session

    await test_engine.dispose()

mock_employment_type_db = [
    EmploymentType(employment_type="Full_time"),
    EmploymentType(employment_type="Freelance"),
    EmploymentType(employment_type="Unemployed"),
]

mock_client_db = [
        Client(
            phone=70000000001,
            age=28,
            monthly_income=45000,
            employment_type_id=1,
            has_property=True,
        ),
        Client(
            phone=70000000002,
            age=28,
            monthly_income=45000,
            employment_type_id=1,
            has_property=True,
        ),
    ]

mock_history_db = [
    History(
        loan_id="loan_70000000001_20260927000000",
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=120,
        status=True,
        close_date=None,
    ),
    History(
        loan_id="loan_70000000001_20261027000000",
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 10, 27),
        term_days=120,
        status=True,
        close_date=None,
    ),
    History(
        loan_id="loan_70000000002_20261027000000",
        owner_id=2,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 10, 27),
        term_days=120,
        status=True,
        close_date=None,
    ),
]

@pytest.fixture(scope="module")
def test_client():
    return TestClient(app)

@pytest_asyncio.fixture(scope="session")
async def async_test_client():
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://test",follow_redirects=True) as c:
        yield c