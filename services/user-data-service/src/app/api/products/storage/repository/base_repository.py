from abc import abstractmethod
from collections.abc import Sequence

from src.app.api.products.domain.schema import FlowType
from src.app.api.products.domain.schema import Product as ProductSchema


class ProductRepository:
    """
    Базовый класс репозитория для кредитных продуктов.
    """

    @abstractmethod
    async def get_flow_types_dict(
        self,
    ) -> dict[str, int]:
        """
        Получение словаря доступных типов потока обработки клиента.
        """

    @abstractmethod
    async def get_products_by_flow_type(
        self, flow_type: FlowType
    ) -> Sequence[ProductSchema]:
        """
        Получение всех продуктов для выбранного типа потока обработки клиента.
        """
