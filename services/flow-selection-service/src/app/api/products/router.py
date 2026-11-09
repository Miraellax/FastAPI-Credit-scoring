from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends

from .domain.schema import FlowSelectionRequest as FlowSelectionRequestSchema
from .domain.schema import FlowSelectionResult as FlowSelectionResultSchema
from .domain.schema import FlowType
from .domain.schema import PhoneNumber as PhoneNumberSchema
from .domain.schema import Product as ProductSchema
from .domain.service import get_flow_resolver, get_get_flow_products

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("/", response_model=FlowSelectionResultSchema)
async def post_get_products(
    flow_selection_data: FlowSelectionRequestSchema,
    flow_resolver: Annotated[
        Callable[[PhoneNumberSchema, str], FlowType], Depends(get_flow_resolver)
    ],
    get_products: Annotated[
        Callable[[FlowType], list[ProductSchema]], Depends(get_get_flow_products)
    ],
) -> FlowSelectionResultSchema:
    """
    Определение типа сценария обработки клиента (pioneer/repeater) и получение списка \
        доступных для сценария продуктов.

    Args:
        flow_selection_data (FlowSelectionRequestSchema): Номер телефона клиента.
        flow_resolver (Annotated[ Callable[[UserDataCreateSchema, str], \
            FlowType], Depends): Метод определения типа сценария клиента \
                (с разрешением зависимостей).
        get_products (Annotated[ Callable[[FlowType], list[ProductSchema]], Depends): \
            Метод получения списка доступных для сценария продуктов \
                (с разрешением зависимостей).

    Returns:
        FlowSelectionResultSchema: _description_
    """
    endpoint_data = "POST api/products"

    flow_type = flow_resolver(flow_selection_data.phone, endpoint_data)
    products = get_products(flow_type)

    result = FlowSelectionResultSchema(flow_type=flow_type, available_products=products)

    return result  # noqa: RET504
