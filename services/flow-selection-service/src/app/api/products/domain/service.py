import json
from collections.abc import Callable, Coroutine
from logging import getLogger
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from requests.exceptions import RetryError
from yaml import safe_load

from src.app.api.products.domain.schema import FlowType, RedisSettings
from src.app.api.products.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.storage.repository import (
    get_product_repository,
    get_profile_repository,
)
from src.app.api.products.storage.repository.base_repository import (
    ProductRepository,
    ProfileRepository,
)
from src.app.redis import RedisConnection

logger = getLogger(__name__)


def get_redis_config() -> RedisSettings:
    with open("config.yaml") as stream:
        config = safe_load(stream)
        return RedisSettings(
            host=config["redis"]["host"],
            port=config["redis"]["port"],
            password=config["redis"]["password"],
            cache_ttl=config["redis"]["cache_ttl"],
            timeout=config["redis"]["timeout"],
            retries_max_attempts=config["redis"]["retries"]["max_attempts"],
            retries_delay=config["redis"]["retries"]["max_attempts"],
            key_prefix=config["redis"]["key_prefix"],
        )


def get_flow_resolver(
    profile_repository: Annotated[ProfileRepository, Depends(get_profile_repository)],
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
            response = await profile_repository.check_profile_exists_by_phone(
                phone_number=phone.root,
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
) -> Callable[
    [FlowType, RedisConnection, str], Coroutine[Any, Any, list[ProductSchema]]
]:
    """
    Разрешение зависимостей для метода получения списка продуктов для типа клиента.

    Returns:
        Метод получения списка продуктов.
    """

    async def get_flow_products(
        flow_type: FlowType, redis_connection: RedisConnection, endpoint_data: str
    ) -> list[ProductSchema]:
        """
        Получение списка доступных продуктов для типа клиента.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        # Получение данных из кэша
        try:
            result = await redis_connection.get_cache(f"products_{flow_type.value}")
            if result is not None:
                return json.loads(result)  # type: ignore[no-any-return]

        except Exception as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = f"Произошла ошибка при подключении к Redis: {err}"

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            ) from err

        # Получение данных из сервиса данных
        try:
            result = await product_repository.get_all_products(  # type: ignore[assignment]
                flow_type=flow_type.value, endpoint_data=endpoint_data
            )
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

        # Сохранение продуктов в кэш
        try:
            if result is not None:
                await redis_connection.set_cache(  # type: ignore[unreachable]
                    f"products_{flow_type.value}",
                    json.dumps(
                        [
                            ProductSchema.model_dump(product, mode="json")
                            for product in result
                        ]
                    ),
                )

        except Exception as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = f"Произошла ошибка при подключении к Redis: {err}"

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            ) from err

        return result  # type: ignore[return-value]

    return get_flow_products
