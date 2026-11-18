from logging import getLogger

from fastapi import status
from requests import Session
from requests.exceptions import RetryError

from src.app.api.products.domain.schema import FlowType, Settings
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.storage.repository.base_repository import (
    ProductRepository,
    ProfileRepository,
)

logger = getLogger(__name__)


class DataServiceProductRepository(ProductRepository):
    """
    Класс репозитория продуктов работающий с сервисом данных user-data-service.
    """

    def __init__(self, settings: Settings, session: Session):
        self.settings = settings
        self.session = session

    async def get_all_products(
        self, flow_type: str, endpoint_data: str
    ) -> list[ProductSchema]:
        """
        Получение списка всех продуктов, доступных для типа флоу.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        try:
            FlowType(flow_type)
        except ValueError as err:
            logger.error(f"{endpoint_data} msg={err}")
            raise err

        address = self.settings.base_url + f"/api/products?flow_type={flow_type}"
        try:
            response = self.session.get(url=address, timeout=self.settings.timeout)
            products = response.json()["products"]
            return [ProductSchema.model_validate(product) for product in products]
        except RetryError:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = (
                "Не удалось получить данные пользователя - произошла ошибка "
                + "при подключении к серверу данных"
            )

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise
        except Exception as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = f"Произошла ошибка при получении данных: {err}"

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise


class DataServiceProfileRepository(ProfileRepository):
    """
    Класс репозитория клиентов работающий с сервисом данных user-data-service.
    """

    def __init__(self, settings: Settings, session: Session):
        self.settings = settings
        self.session = session

    async def check_profile_exists_by_phone(
        self, phone_number: str, endpoint_data: str
    ) -> bool:
        """
        Проверка существования профиля клиента по номеру телефона.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        address = self.settings.base_url + f"/api/user-data?phone={phone_number}"
        try:
            response = self.session.get(url=address, timeout=self.settings.timeout)

            return response.status_code == 200
        except RetryError as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = (
                "Не удалось получить данные пользователя - произошла ошибка "
                + "при подключении к серверу данных"
            )

            logger.error(
                f"{endpoint_data} phone_number={phone_number} "
                + f"status={status_code} msg={msg}"
            )
            raise err
