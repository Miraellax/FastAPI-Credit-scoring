import json
import logging

from fastapi import status
from requests import Session
from requests.exceptions import RetryError

from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Settings
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def post_client_and_history(
    client: UserDataCreateSchema,
    history: HistoryCreateSchema,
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
        "loan_entry": {
            "loan_id": history.loan_id,
            "status": history.status.value,
            "close_date": (
                history.close_date
                if history.close_date is None
                else history.close_date.strftime("%Y-%m-%d")
            ),
            # owner_id определяется после загрузки клиента в БД
            "owner_id": -1,
            "product_name": history.product_name,
            "amount": history.amount,
            "issue_date": history.issue_date.strftime("%Y-%m-%d"),
            "term_days": history.term_days,
        },
    }

    try:
        response = session.put(
            url=address, json=json.dumps(body), timeout=settings.timeout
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


def post_history(
    phone_number: PhoneNumberSchema,
    history: HistoryCreateSchema,
    settings: Settings,
    session: Session,
    endpoint_data: str,
) -> int:
    address = settings.base_url + "/api/user-data"
    body = {
        "phone": {"phone_number": phone_number.phone_number},
        "loan_entry": {
            "loan_id": history.loan_id,
            "status": history.status.value,
            "close_date": history.close_date
            if history.close_date is None
            else history.close_date.strftime("%Y-%m-%d"),
            # owner_id определяется после загрузки клиента в БД
            "owner_id": -1,
            "product_name": history.product_name,
            "amount": history.amount,
            "issue_date": history.issue_date.strftime("%Y-%m-%d"),
            "term_days": history.term_days,
        },
    }

    try:
        response = session.put(
            url=address, json=json.dumps(body), timeout=settings.timeout
        )
        return response.status_code
    except RetryError:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        msg = (
            "Не удалось получить данные пользователя - произошла ошибка "
            + "при подключении к серверу данных"
        )

        logger.error(
            f"{endpoint_data} phone_number={phone_number.phone_number} "
            + f"status={status_code} msg={msg}"
        )
        return status_code


def get_client_data_by_number(
    phone_number: str, settings: Settings, session: Session, endpoint_data: str
) -> tuple[int, UserDataSchema | None, list[HistorySchema] | None]:
    address = settings.base_url + f"/api/user-data?phone={phone_number}"
    try:
        response = session.get(url=address, timeout=settings.timeout)
        if response.status_code == status.HTTP_404_NOT_FOUND:
            return response.status_code, None, None

        histories = []
        for history in response.json()["history"]:
            histories.append(HistorySchema.model_validate(history))
        return (
            response.status_code,
            UserDataSchema.model_validate(response.json()["client"]),
            histories,
        )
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
        return status_code, None, None
