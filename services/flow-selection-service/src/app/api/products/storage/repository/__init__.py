from collections.abc import AsyncGenerator
from typing import Annotated, Any

import yaml
from fastapi import Depends
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from src.app.api.products.domain.schema import Settings
from src.app.api.products.storage.repository.base_repository import (
    ProductRepository,
    ProfileRepository,
)
from src.app.api.products.storage.repository.data_service_repository import (
    DataServiceProductRepository,
    DataServiceProfileRepository,
)


def get_data_service_config() -> Settings:
    """
    Чтение файла конфигурации с параметрами сервиса данных и настройками подключения.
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
    Получение подключения к сервису данных для выполнения запросов.

    Args:
        settings (Settings): Схема конфигурации с параметрами сервиса данных.
    """
    session = Session()
    retry = Retry(
        total=settings.retries_max_attempts,
        backoff_factor=settings.retries_delay,
        status_forcelist=[408, 500, 502, 503, 504],
    )
    session.mount(prefix=settings.base_url, adapter=HTTPAdapter(max_retries=retry))

    return session


async def get_profile_repository() -> AsyncGenerator[ProfileRepository, Any]:
    """
    Получение репозитория клиентов с подключением к сервису данных.
    """
    data_service_settings = get_data_service_config()
    data_service_session = get_user_data_session(data_service_settings)

    yield DataServiceProfileRepository(
        session=data_service_session, settings=data_service_settings
    )


async def get_product_repository() -> AsyncGenerator[ProductRepository, Any]:
    """
    Получение репозитория продуктов с подключением к сервису данных (пока локальная БД).
    """
    data_service_settings = get_data_service_config()
    data_service_session = get_user_data_session(data_service_settings)

    yield DataServiceProductRepository(
        session=data_service_session,
        settings=data_service_settings,
    )
