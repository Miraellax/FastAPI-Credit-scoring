import logging
from collections.abc import Callable, Coroutine, Sequence
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from opentelemetry import trace

from src.app.api.products.domain.schema import FlowType, GetProductsResult
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.domain.service import get_get_flow_products

tracer = trace.get_tracer(__name__)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("", response_model=GetProductsResult)
async def get_products(
    flow_type: FlowType,
    get_flow_products: Annotated[
        Callable[[FlowType], Coroutine[Any, Any, Sequence[ProductSchema]]],
        Depends(get_get_flow_products),
    ],
) -> GetProductsResult:
    endpoint_data = "GET api/products"
    # Получение продуктов
    with tracer.start_as_current_span("get_products") as span:
        span.set_attribute("endpoint", endpoint_data)
        span.add_event("getting_products")

        products = await get_flow_products(flow_type)

        result = GetProductsResult(products=products)

        return result  # noqa: RET504
