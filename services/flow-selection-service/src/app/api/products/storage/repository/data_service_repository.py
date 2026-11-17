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
from src.app.database import (
    get_db_products_pioneer_connection,
    get_db_products_repeater_connection,
)

logger = getLogger(__name__)


class DataServiceProductRepository(ProductRepository):
    """
    Класс репозитория продуктов работающий с сервисом данных user-data-service.
    """

    def __init__(self, settings: Settings, session: Session):
        self.settings = settings
        self.session = session

    async def get_all_products(self, flow_type: str) -> list[ProductSchema]:
        """
        Получение списка всех продуктов, доступных для типа флоу.
        """
        if flow_type == FlowType.PIONEER.value:
            pioneer_db = get_db_products_pioneer_connection()
            return [ProductSchema.model_validate(product) for product in pioneer_db]
        if flow_type == FlowType.REPEATER.value:
            repeater_db = get_db_products_repeater_connection()
            return [ProductSchema.model_validate(product) for product in repeater_db]
        raise TypeError(f'Тип сценария "{flow_type}" не поддерживается')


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
