import logging

from fastapi import status
from requests import Session
from requests.exceptions import RetryError

from ..domain.schema import Product as ProductSchema
from ..domain.schema import Settings
from .models import Product as ProductModel

logger = logging.getLogger(__name__)


def check_client_by_number(
    phone_number: str, settings: Settings, session: Session, endpoint_data: str
) -> int:
    """
    Проверка существования профиля клиента в сервисе данных.

    Args:
        phone_number (str): Номер телефона.
        settings (Settings): Настройки подключения к сервису данных.
        session (Session): Сессия подключения к сервису данных.
        endpoint_data (str): Путь эндпоинта для логирования ошибок.

    Returns:
        int: Код ответа запроса клиента (200 - существует, 404 - не существует, \
            другие - ошибка запроса)
    """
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


def get_all_products(db: list[ProductModel]) -> list[ProductSchema]:
    """
    Получение списка всех продуктов локальной базы данных.

    Args:
        db (list[ProductModel]): Подключение к локальной базе данных.

    Returns:
        list[ProductSchema]: Список схем продуктов.
    """
    return [ProductSchema.model_validate(product) for product in db]
