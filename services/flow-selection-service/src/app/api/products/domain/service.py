import logging
from collections.abc import Callable
from typing import Annotated

import yaml
from fastapi import Depends, HTTPException, status
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from ....database import (
    get_db_products_pioneer_connection,
    get_db_products_repeater_connection,
)
from ..storage.dao import check_client_by_number, get_all_products
from ..storage.models import Product as ProductModel
from .schema import FlowType, Settings
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema

logger = logging.getLogger(__name__)


def get_data_service_config() -> Settings:
    """
    Чтение файла конфигурации с параметрами сервиса данных и \
        настройками подключения к нему \
        (количество попыток и время ожидания запроса).

    Returns:
        Settings: Схема конфигурации с параметрами и настройками.
    """
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return Settings(
            base_url=config["data_service"]["base_url"],
            timeout=config["data_service"]["timeout"],
            retries_max_attempts=config["data_service"]["retries"]["max_attempts"],
            retries_delay=config["data_service"]["retries"]["delay"],
        )


def get_user_data_session(
    settings: Annotated[Settings, Depends(get_data_service_config)],
) -> Session:
    """
    Получение подключения к сервису данных для выполнения запросов к нему.

    Args:
        settings (Annotated[Settings, Depends): Схема конфигурации с параметрами \
            сервиса данных и настройками подключения к нему.

    Returns:
        Session: Сессия подключения к сервису данных.
    """
    session = Session()
    retry = Retry(
        total=settings.retries_max_attempts,
        backoff_factor=settings.retries_delay,
        status_forcelist=[408, 500, 502, 503, 504],
    )
    session.mount(prefix=settings.base_url, adapter=HTTPAdapter(max_retries=retry))

    return session


def get_flow_resolver(
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[PhoneNumberSchema, str], FlowType]:
    """
    Метод с разрешением зависимостей для определения типа сценария обработки клиента.

    Args:
        user_data_settings (Annotated[Settings, Depends): Настройки подключения \
            к сервису данных.
        user_data_session (Annotated[Session, Depends): Сессия подключения \
            к сервису данных.

    Returns:
        Callable[[PhoneNumberSchema, str], FlowType]: Метод определения сценария \
            обработки клиента.
    """

    def resolve_flow(phone: PhoneNumberSchema, endpoint_data: str) -> FlowType:
        """
        Определение сценария обработки клиента - pioneer/repeater.

        Args:
            phone (PhoneNumberSchema): Номер телефона клиента.
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Raises:
            HTTPException: Произошла ошибка при подключении к серверу данных.

        Returns:
            FlowType: Тип сценария обработки клиента.
        """
        # Проверка наличия клиента в бд через user-data-service
        response_code = check_client_by_number(
            phone_number=phone.phone_number,
            settings=user_data_settings,
            session=user_data_session,
            endpoint_data=endpoint_data,
        )

        # Определение типа клиента
        if response_code == status.HTTP_404_NOT_FOUND:
            flow_type = FlowType.PIONEER
        elif response_code == status.HTTP_200_OK:
            flow_type = FlowType.REPEATER
        else:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = "Произошла ошибка при подключении к серверу данных"

            logger.error(
                f"{endpoint_data} phone_number={phone.phone_number} "
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            )

        return flow_type

    return resolve_flow


def get_get_flow_products(
    products_pioneer: Annotated[
        list[ProductModel], Depends(get_db_products_pioneer_connection)
    ],
    products_repeater: Annotated[
        list[ProductModel], Depends(get_db_products_repeater_connection)
    ],
) -> Callable[[FlowType], list[ProductSchema]]:
    """
    Метод с разрешением зависимостей для получения списка продуктов на основе \
        сценария обработки клиента.

    Args:
        products_pioneer (Annotated[ list[ProductModel], Depends): Подключение к базе \
            данных с продуктами для pioneer клиентов (пока - объект локальной БД).
        products_repeater (Annotated[ list[ProductModel], Depends): Подключение к базе \
            данных с продуктами для repeater клиентов (пока - объект локальной БД).

    Returns:
        Callable[[FlowType], list[ProductSchema]]: Метод получения списка продуктов.
    """

    def get_flow_products(flow_type: FlowType) -> list[ProductSchema]:
        """
        Получение списка доступных продуктов на основе сценария обработки клиента.

        Args:
            flow_type (FlowType): Тип сценария обработки клиента.

        Raises:
            TypeError: Тип сценария ... не поддерживается

        Returns:
            list[ProductSchema]: Список продуктов.
        """
        if flow_type is FlowType.PIONEER:
            product_models = get_all_products(products_pioneer)
            return [ProductSchema.model_validate(p) for p in product_models]
        if flow_type is FlowType.REPEATER:
            product_models = get_all_products(products_repeater)
            return [ProductSchema.model_validate(p) for p in product_models]
        raise TypeError(f'Тип сценария "{flow_type}" не поддерживается')

    return get_flow_products
