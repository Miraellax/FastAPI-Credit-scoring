from abc import abstractmethod

from src.app.api.products.domain.schema import Product as ProductSchema


class ProductRepository:
    """
    Базовый класс репозитория для кредитных продуктов.
    """

    @abstractmethod
    async def get_all_products(
        self, flow_type: str, endpoint_data: str
    ) -> list[ProductSchema]:
        """
        Получение списка всех продуктов, доступных для типа флоу.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """


class ProfileRepository:
    """
    Базовый класс репозитория для профилей клиентов.
    """

    @abstractmethod
    async def check_profile_exists_by_phone(
        self, phone_number: str, endpoint_data: str
    ) -> bool:
        """
        Проверка существования профиля клиента по номеру телефона.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
