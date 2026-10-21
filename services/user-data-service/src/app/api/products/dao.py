from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import FlowType as FlowTypeModel
from .models import Product as ProductModel
from .schema import FlowType as FlowTypeEnum
from .schema import Product as ProductSchema


async def get_flow_types_dict(db: AsyncSession) -> dict[str, int]:
    q = select(FlowTypeModel)

    r = (await db.execute(q)).scalars().all()

    return {flow_type.flow_type: flow_type.id for flow_type in r}


async def get_products_by_flow_type(
    db: AsyncSession, flow_type: FlowTypeEnum
) -> Sequence[ProductSchema]:
    flow_types_dict = await get_flow_types_dict(db)

    q = select(ProductModel).filter(
        ProductModel.flow_type_id == flow_types_dict[flow_type.value]
    )

    r = (await db.execute(q)).scalars().all()
    return [
        ProductSchema(
            id=product_model.id,
            name=product_model.name,
            max_amount=product_model.max_amount,
            term_days=product_model.term_days,
            interest_rate_daily=product_model.interest_rate_daily,
        )
        for product_model in r
    ]
