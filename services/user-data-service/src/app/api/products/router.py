import logging
from collections.abc import Callable, Coroutine, Sequence
from typing import Annotated, Any

from fastapi import APIRouter, Depends

from .schema import FlowType, GetProductsResult
from .schema import Product as ProductSchema
from .service import get_get_flow_products

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("/", response_model=GetProductsResult)
async def get_products(
    flow_type: FlowType,
    get_flow_products: Annotated[
        Callable[[FlowType], Coroutine[Any, Any, Sequence[ProductSchema]]],
        Depends(get_get_flow_products),
    ],
) -> GetProductsResult:
    # Получение продуктов
    products = await get_flow_products(flow_type)

    result = GetProductsResult(products=products)

    return result  # noqa: RET504
