from collections.abc import AsyncGenerator
from typing import Any

from src.app.api.user_data.storage.repository.base_repository import (
    ClientRepository,
    HistoryRepository,
)
from src.app.api.user_data.storage.repository.sqlalchemy_repository import (
    SQLAlchemyClientRepository,
    SQLAlchemyHistoryRepository,
)
from src.app.database import get_db_clients_connection, get_db_histories_connection


async def get_client_repository() -> AsyncGenerator[ClientRepository, Any]:
    """
    Получение репозитория клиентов с подключением к базе данных.
    """
    yield SQLAlchemyClientRepository(db=get_db_clients_connection())


async def get_history_repository() -> AsyncGenerator[HistoryRepository, Any]:
    """
    Получение репозитория кредитных историй с подключением к базе данных.
    """
    yield SQLAlchemyHistoryRepository(db=get_db_histories_connection())
