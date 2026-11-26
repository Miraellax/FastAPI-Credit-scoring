from collections.abc import Callable, Coroutine, Sequence
from typing import Annotated, Any

from fastapi import Depends

from src.app.api.products.domain.schema import FlowType
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.storage.repository import get_product_repository
from src.app.api.products.storage.repository.base_repository import ProductRepository


def get_get_flow_products(
    product_repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> Callable[[FlowType], Coroutine[Any, Any, Sequence[ProductSchema]]]:
    """
    Разрешение зависимостей для метода получения всех продуктов типа обработки клиента.

    Returns:
        Метод получения продуктов типа обработки клиента.
    """

    async def get_flow_products(
        flow_type: FlowType,
    ) -> Sequence[ProductSchema]:
        """
        Получение доступных кредитных продуктов для типа обработки клиента.
        """
        return await product_repository.get_products_by_flow_type(flow_type=flow_type)

    return get_flow_products
