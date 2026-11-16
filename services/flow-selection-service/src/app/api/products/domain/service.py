from collections.abc import Callable, Coroutine
from logging import getLogger
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from requests.exceptions import RetryError

from src.app.api.products.domain.schema import FlowType
from src.app.api.products.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.storage.repository import (
    get_client_repository,
    get_product_repository,
)
from src.app.api.products.storage.repository.base_repository import (
    ClientRepository,
    ProductRepository,
)

logger = getLogger(__name__)


def get_flow_resolver(
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[[PhoneNumberSchema, str], Coroutine[Any, Any, FlowType]]:
    """
    Разрешение зависимостей для метода определения типа клиента.

    Returns:
        Метод определения типа клиента.
    """

    async def resolve_flow(phone: PhoneNumberSchema, endpoint_data: str) -> FlowType:
        """
        Определение сценария обработки клиента - pioneer/repeater.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        try:
            # Проверка наличия клиента в бд через user-data-service
            response = await client_repository.check_client_exists_by_phone(
                phone_number=phone.phone_number,
                endpoint_data=endpoint_data,
            )

            # Определение типа клиента
            if response is False:
                return FlowType.PIONEER
            return FlowType.REPEATER
        except RetryError as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = (
                "Не удалось получить данные пользователя - произошла ошибка "
                + "при подключении к серверу данных"
            )

            logger.error(
                f"{endpoint_data} phone_number={phone} "
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            ) from err

    return resolve_flow


def get_get_flow_products(
    product_repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> Callable[[FlowType, str], Coroutine[Any, Any, list[ProductSchema]]]:
    """
    Разрешение зависимостей для метода получения списка продуктов для типа клиента.

    Returns:
        Метод получения списка продуктов.
    """

    async def get_flow_products(
        flow_type: FlowType, endpoint_data: str
    ) -> list[ProductSchema]:
        """
        Получение списка доступных продуктов для типа клиента.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        try:
            return await product_repository.get_all_products(flow_type=flow_type.value)
        except RetryError as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = (
                "Не удалось получить данные пользователя - произошла ошибка "
                + "при подключении к серверу данных"
            )

            logger.error(f"{endpoint_data} status={status_code} msg={msg}")
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            ) from err

    return get_flow_products
