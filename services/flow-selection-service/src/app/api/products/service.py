import logging
from collections.abc import Callable
from typing import Annotated

import yaml
from fastapi import Depends, HTTPException, status
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from ...database import (
    get_db_products_pioneer_connection,
    get_db_products_repeater_connection,
)
from .dao import check_client_by_number, get_all_products, post_client
from .models import Product as ProductModel
from .schema import FlowType, Settings
from .schema import Product as ProductSchema
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def get_data_service_config() -> Settings:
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
) -> Callable[[UserDataCreateSchema, str], FlowType]:
    def resolve_flow(client: UserDataCreateSchema, endpoint_data: str) -> FlowType:
        # Проверка наличия клиента в бд через user-data-service
        response_code = check_client_by_number(
            phone_number=client.phone.phone_number,
            settings=user_data_settings,
            session=user_data_session,
            endpoint_data=endpoint_data,
        )

        # Определение типа клиента
        if response_code == status.HTTP_404_NOT_FOUND:
            flow_type = FlowType.PIONEER
            # Сохранение клиента в БД через user-data-service
            response_code = post_client(
                client=client,
                settings=user_data_settings,
                session=user_data_session,
                endpoint_data=endpoint_data,
            )
            if response_code != status.HTTP_201_CREATED:
                status_code = status.HTTP_502_BAD_GATEWAY
                msg = "Не удалось сохранить данные клиента"

                logger.error(
                    f"{endpoint_data} phone_number={client.phone.phone_number} "
                    + f"status={status_code} msg={msg}"
                )
                raise HTTPException(
                    status_code=status_code,
                    detail=msg,
                )

        elif response_code == status.HTTP_200_OK:
            flow_type = FlowType.REPEATER
        else:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = "Произошла ошибка при подключении к серверу данных"

            logger.error(
                f"{endpoint_data} phone_number={client.phone.phone_number} "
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
    def get_flow_products(flow_type: FlowType) -> list[ProductSchema]:
        # Определение списка продуктов
        if flow_type is FlowType.PIONEER:
            product_models = get_all_products(products_pioneer)
            return [ProductSchema.model_validate(p) for p in product_models]
        if flow_type is FlowType.REPEATER:
            product_models = get_all_products(products_repeater)
            return [ProductSchema.model_validate(p) for p in product_models]
        raise TypeError(f'Тип потока "{flow_type}" не поддерживается')

    return get_flow_products
