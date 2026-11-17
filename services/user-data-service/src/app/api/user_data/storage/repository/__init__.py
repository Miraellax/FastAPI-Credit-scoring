from collections.abc import AsyncGenerator
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.api.user_data.storage.repository.base_repository import (
    HistoryRepository,
    ProfileRepository,
)
from src.app.api.user_data.storage.repository.sqlalchemy_repository import (
    SQLAlchemyHistoryRepository,
    SQLAlchemyProfileRepository,
)
from src.app.database import get_db


async def get_profile_repository(
    db: Annotated[(AsyncSession), Depends(get_db)],
) -> AsyncGenerator[ProfileRepository, Any]:
    """
    Получение репозитория клиентов с подключением к базе данных.
    """
    yield SQLAlchemyProfileRepository(db=db)


async def get_history_repository(
    db: Annotated[(AsyncSession), Depends(get_db)],
) -> AsyncGenerator[HistoryRepository, Any]:
    """
    Получение репозитория кредитных историй с подключением к базе данных.
    """
    yield SQLAlchemyHistoryRepository(db=db)
