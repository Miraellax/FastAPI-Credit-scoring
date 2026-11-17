import os
from collections.abc import AsyncGenerator
from datetime import date
from typing import Any

import dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.app.api.user_data.storage.models import Client, History

from . import lazy

dotenv.load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = (
    f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = lazy(lambda: create_async_engine(DATABASE_URL, echo=True))

session_maker = lazy(
    lambda: async_sessionmaker(
        engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        class_=AsyncSession,
    )
)


async def get_db() -> AsyncGenerator[Any, AsyncSession]:
    async with session_maker() as session:
        yield session


def get_db_session() -> AsyncSession:
    return session_maker()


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
        id=2,
        phone="70000000004",
        age=18,
        monthly_income=50000,
        employment_type="Freelance",
        has_property=True,
    ),
    # AdvantagePlus
    Client(
        id=3,
        phone="70000000005",
        age=18,
        monthly_income=50000,
        employment_type="Full_time",
        has_property=True,
    ),
    # PrimeCredit
    Client(
        id=4,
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
        loan_id="loan_79123456789_20260927000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=120,
        status="open",
        close_date=None,
    ),
    History(
        loan_id="loan_70000000000_20260930000000",
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 30),
        term_days=120,
        status="closed",
        close_date=date(2026, 10, 1),
    ),
]


def get_db_histories_connection() -> list[History]:
    return histories
