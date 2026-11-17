from collections.abc import AsyncGenerator
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.api.products.storage.repository.base_repository import ProductRepository
from src.app.api.products.storage.repository.sqlalchemy_repository import (
    SQLAlchemyProductRepository,
)
from src.app.database import get_db


async def get_product_repository(
    db: Annotated[(AsyncSession), Depends(get_db)],
) -> AsyncGenerator[ProductRepository, Any]:
    """
    Получение репозитория кредитных продуктов с подключением к базе данных.
    """
    yield SQLAlchemyProductRepository(db=db)
