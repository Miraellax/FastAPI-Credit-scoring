from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends

from .schema import FlowSelectionRequest as FlowSelectionRequestSchema
from .schema import FlowSelectionResult as FlowSelectionResultSchema
from .schema import FlowType
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .service import get_flow_resolver, get_get_flow_products

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("/", response_model=FlowSelectionResultSchema)
async def post_get_products(
    flow_selection_data: FlowSelectionRequestSchema,
    flow_resolver: Annotated[
        Callable[[PhoneNumberSchema], FlowType], Depends(get_flow_resolver)
    ],
    get_products: Annotated[
        Callable[[FlowType], list[ProductSchema]], Depends(get_get_flow_products)
    ],
) -> FlowSelectionResultSchema:
    flow_type = flow_resolver(flow_selection_data.phone_number)
    products = get_products(flow_type)

    result = FlowSelectionResultSchema(flow_type=flow_type, available_products=products)

    return result  # noqa: RET504
