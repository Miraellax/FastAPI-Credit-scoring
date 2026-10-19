import os
from collections.abc import AsyncGenerator
from typing import Any

import dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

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
