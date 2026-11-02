import json
import logging
from collections.abc import Callable, Coroutine
from typing import Annotated, Any

import yaml
from fastapi import Depends, HTTPException, status
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from ...redis import RedisConnection
from .dao import check_client_by_number, get_products_by_flow_type, post_client
from .schema import DataServiceSettings, FlowType, RedisSettings
from .schema import Product as ProductSchema
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def get_data_service_config() -> DataServiceSettings:
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return DataServiceSettings(
            base_url=config["data_service"]["base_url"],
            timeout=config["data_service"]["timeout"],
            retries_max_attempts=config["data_service"]["retries"]["max_attempts"],
            retries_delay=config["data_service"]["retries"]["delay"],
        )


def get_redis_config() -> RedisSettings:
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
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


def get_user_data_session(
    settings: Annotated[DataServiceSettings, Depends(get_data_service_config)],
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
    user_data_settings: Annotated[
        DataServiceSettings, Depends(get_data_service_config)
    ],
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


async def get_products(
    flow_type: FlowType,
    user_data_settings: DataServiceSettings,
    user_data_session: Session,
    redis_connection: RedisConnection,
    endpoint_data: str,
) -> list[ProductSchema] | None:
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
        result = get_products_by_flow_type(  # type: ignore[assignment]
            flow_type=flow_type,
            settings=user_data_settings,
            session=user_data_session,
            endpoint_data=endpoint_data,
        )

    except Exception as err:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        msg = f"Произошла ошибка при подключении к серверу данных: {err}"

        logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
        raise HTTPException(
            status_code=status_code,
            detail=msg,
        ) from err

    # Сохранение продуктов в кэш
    try:
        await redis_connection.set_cache(
            f"products_{flow_type.value}", json.dumps(result)
        )

    except Exception as err:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        msg = f"Произошла ошибка при подключении к Redis: {err}"

        logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
        raise HTTPException(
            status_code=status_code,
            detail=msg,
        ) from err

    return result


def get_get_flow_products(
    user_data_settings: Annotated[
        DataServiceSettings, Depends(get_data_service_config)
    ],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[
    [FlowType, RedisConnection, str], Coroutine[Any, Any, list[ProductSchema]]
]:
    async def get_flow_products(
        flow_type: FlowType, redis_connection: RedisConnection, endpoint_data: str
    ) -> list[ProductSchema]:
        # Определение списка продуктов
        if flow_type is FlowType.PIONEER:
            products_pioneer = await get_products(
                flow_type=flow_type,
                user_data_session=user_data_session,
                user_data_settings=user_data_settings,
                redis_connection=redis_connection,
                endpoint_data=endpoint_data,
            )
            if products_pioneer:
                return [ProductSchema.model_validate(p) for p in products_pioneer]
            return []
        if flow_type is FlowType.REPEATER:
            products_repeater = await get_products(
                flow_type=flow_type,
                user_data_session=user_data_session,
                user_data_settings=user_data_settings,
                redis_connection=redis_connection,
                endpoint_data=endpoint_data,
            )
            if products_repeater:
                return [ProductSchema.model_validate(p) for p in products_repeater]
            return []
        raise TypeError(f'Тип потока "{flow_type}" не поддерживается')

    return get_flow_products
