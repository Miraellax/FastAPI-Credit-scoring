from collections.abc import Callable, Coroutine, Sequence
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_db
from .dao import get_products_by_flow_type
from .schema import FlowType
from .schema import Product as ProductSchema


def get_get_flow_products(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[FlowType], Coroutine[Any, Any, Sequence[ProductSchema]]]:
    async def get_flow_products(
        flow_type: FlowType,
    ) -> Sequence[ProductSchema]:
        return await get_products_by_flow_type(db=db, flow_type=flow_type)

    return get_flow_products
