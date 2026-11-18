from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request

from src.app.api.products.domain.schema import (
    FlowSelectionRequest as FlowSelectionRequestSchema,
)
from src.app.api.products.domain.schema import (
    FlowSelectionResult as FlowSelectionResultSchema,
)
from src.app.api.products.domain.schema import FlowType
from src.app.api.products.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.domain.service import get_flow_resolver, get_get_flow_products
from src.app.redis import RedisConnection

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("/", response_model=FlowSelectionResultSchema)
async def post_get_products(
    request: Request,
    flow_selection_data: FlowSelectionRequestSchema,
    flow_resolver: Annotated[
        Callable[[PhoneNumberSchema, str], Coroutine[Any, Any, FlowType]],
        Depends(get_flow_resolver),
    ],
    get_products: Annotated[
        Callable[
            [FlowType, RedisConnection, str], Coroutine[Any, Any, list[ProductSchema]]
        ],
        Depends(get_get_flow_products),
    ],
) -> FlowSelectionResultSchema:
    """
    Определение типа клиента (pioneer/repeater) и получение списка доступных продуктов.

    Args:
        flow_selection_data (FlowSelectionRequestSchema): Номер телефона клиента.

    Returns:
        Тип клиента и список доступных продуктов.
    """
    endpoint_data = "POST api/products"

    flow_type = await flow_resolver(flow_selection_data.phone, endpoint_data)
    products = await get_products(
        flow_type, request.app.state.redis_connection, endpoint_data
    )

    result = FlowSelectionResultSchema(flow_type=flow_type, available_products=products)

    return result  # noqa: RET504
