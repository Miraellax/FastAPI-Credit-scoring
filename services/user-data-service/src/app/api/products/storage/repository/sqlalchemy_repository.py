from collections.abc import Sequence
from logging import getLogger

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.api.products.domain.schema import FlowType
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.storage.models import FlowType as FlowTypeModel
from src.app.api.products.storage.models import Product as ProductModel
from src.app.api.products.storage.repository.base_repository import ProductRepository

logger = getLogger(__name__)


class SQLAlchemyProductRepository(ProductRepository):
    """
    Класс репозитория для клиентов, работающий с SQLAlchemy и PostgreSQL.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_flow_types_dict(
        self,
    ) -> dict[str, int]:
        """
        Получение словаря доступных типов потока обработки клиента.
        """
        query = select(FlowTypeModel)

        result = (await self.db.execute(query)).scalars().all()

        return {flow_type.flow_type: flow_type.id for flow_type in result}

    async def get_products_by_flow_type(
        self, flow_type: FlowType
    ) -> Sequence[ProductSchema]:
        """
        Получение всех продуктов для выбранного типа потока обработки клиента.
        """
        flow_types_dict = await self.get_flow_types_dict()

        query = select(ProductModel).filter(
            ProductModel.flow_type_id == flow_types_dict[flow_type.value]
        )

        result = (await self.db.execute(query)).scalars().all()
        return [
            ProductSchema(
                id=product_model.id,
                name=product_model.name,
                max_amount=product_model.max_amount,
                term_days=product_model.term_days,
                interest_rate_daily=product_model.interest_rate_daily,
            )
            for product_model in result
        ]
