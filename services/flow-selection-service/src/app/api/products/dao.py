import logging

from fastapi import status
from opentelemetry import trace
from opentelemetry.propagate import inject
from requests import Session
from requests.exceptions import RetryError

from .schema import DataServiceSettings, FlowType
from .schema import Product as ProductSchema
from .schema import UserDataCreate as UserDataCreateSchema

tracer = trace.get_tracer(__name__)
logger = logging.getLogger(__name__)


def check_client_by_number(
    phone_number: str,
    settings: DataServiceSettings,
    session: Session,
    endpoint_data: str,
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
    settings: DataServiceSettings,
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


def get_products_by_flow_type(
    flow_type: FlowType,
    settings: DataServiceSettings,
    session: Session,
    endpoint_data: str,
) -> list[ProductSchema]:
    # OPTL tracing
    with tracer.start_as_current_span("get_products") as span:
        span.set_attribute("endpoint", endpoint_data)
        span.set_attribute("target", "user-data-service")
        span.add_event("getting_products")

        headers: dict[str, str] = {}
        inject(headers)

        address = settings.base_url + f"/api/products?flow_type={flow_type.value}"
        try:
            response = session.get(
                url=address, timeout=settings.timeout, headers=headers
            )
            return response.json()["products"]  # type: ignore[no-any-return]
        except RetryError:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = (
                "Не удалось получить данные пользователя - произошла ошибка "
                + "при подключении к серверу данных"
            )

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise
        except Exception as err:
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            msg = f"Произошла ошибка при получении данных: {err}"

            logger.error(f"{endpoint_data} " + f"status={status_code} msg={msg}")
            raise
