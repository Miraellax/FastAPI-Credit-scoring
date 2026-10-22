from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request

from ...redis import RedisConnection
from .schema import FlowSelectionRequest as FlowSelectionRequestSchema
from .schema import FlowSelectionResult as FlowSelectionResultSchema
from .schema import FlowType
from .schema import Product as ProductSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .service import get_flow_resolver, get_get_flow_products

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("/", response_model=FlowSelectionResultSchema)
async def post_get_products(
    request: Request,
    flow_selection_data: FlowSelectionRequestSchema,
    flow_resolver: Annotated[
        Callable[[UserDataCreateSchema, str], FlowType], Depends(get_flow_resolver)
    ],
    get_products: Annotated[
        Callable[
            [FlowType, RedisConnection, str], Coroutine[Any, Any, list[ProductSchema]]
        ],
        Depends(get_get_flow_products),
    ],
) -> FlowSelectionResultSchema:
    endpoint_data = "POST api/products"

    flow_type = flow_resolver(flow_selection_data.client, endpoint_data)
    products = await get_products(
        flow_type, request.app.state.redis_connection, endpoint_data
    )

    result = FlowSelectionResultSchema(flow_type=flow_type, available_products=products)

    return result  # noqa: RET504
