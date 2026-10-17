import logging

from fastapi import status
from requests import Session
from requests.exceptions import RetryError

from .models import Product as ProductModel
from .schema import Product as ProductSchema
from .schema import Settings
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def check_client_by_number(
    phone_number: str, settings: Settings, session: Session, endpoint_data: str
) -> int:
    address = settings.base_url + f"/api/user-data?phone={phone_number}"
    try:
        response = session.get(url=address, timeout=settings.timeout)
        return response.status_code
    except RetryError:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        msg = (
            "Не удалось получить данные пользователя - произошла ошибка "
            + "при подключении к серверу данных"
        )

        logger.error(
            f"{endpoint_data} phone_number={phone_number} "
            + f"status={status_code} msg={msg}"
        )
        return status_code


def post_client(
    client: UserDataCreateSchema,
    settings: Settings,
    session: Session,
    endpoint_data: str,
) -> int:
    address = settings.base_url + "/api/user-data"
    body = {
        "phone": {"phone_number": client.phone.phone_number},
        "profile": {
            "age": client.age,
            "monthly_income": client.monthly_income,
            "employment_type": client.employment_type.value,
            "has_property": client.has_property,
        },
    }

    try:
        response = session.put(
            url=address,
            json=body,
            timeout=settings.timeout,
        )
        return response.status_code
    except RetryError:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        msg = (
            "Не удалось получить данные пользователя - произошла ошибка "
            + "при подключении к серверу данных"
        )

        logger.error(
            f"{endpoint_data} phone_number={client.phone.phone_number} "
            + f"status={status_code} msg={msg}"
        )
        return status_code


def get_all_products(db: list[ProductModel]) -> list[ProductSchema]:
    return [ProductSchema.model_validate(product) for product in db]
