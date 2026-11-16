from logging import getLogger

from fastapi import status
from requests import Session
from requests.exceptions import RetryError

from src.app.api.scoring.domain.schema import History as HistorySchema
from src.app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.scoring.domain.schema import Settings
from src.app.api.scoring.domain.schema import UserData as UserDataSchema
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.scoring.storage.repository.base_repository import (
    ClientRepository,
)
from src.app.kafka_producer import KafkaProducer

logger = getLogger(__name__)


class DataServiceClientRepository(ClientRepository):
    """
    Класс репозитория клиентов работающий с сервисом данных user-data-service \
        напрямую и через Kafka.
    """

    def __init__(
        self, settings: Settings, session: Session, kafka_producer: KafkaProducer
    ):
        self.settings = settings
        self.session = session
        self.kafka_producer = kafka_producer

    async def post_client_and_history(
        self,
        client: UserDataCreateSchema,
        history: HistoryCreateSchema,
        endpoint_data: str,
    ) -> int:
        """
        Запись данных профиля клиента и его кредитной истории в сервис данных.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Код ответа от сервера данных (201 - успешная запись).
        """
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
            await self.kafka_producer.send(message=body)
            return status.HTTP_201_CREATED
        except Exception as err:
            # Возвращаем OK несмотря на ошибку отправки
            status_code = status.HTTP_200_OK
            msg = (
                "Не удалось отправить данные пользователя - произошла ошибка "
                + f"при подключении к Kafka: {err}"
            )

            logger.error(
                f"{endpoint_data} phone_number={client.phone.phone_number} "
                + f"status={status_code} msg={msg}"
            )
            return status_code

    async def post_history(
        self,
        phone_number: PhoneNumberSchema,
        history: HistoryCreateSchema,
        endpoint_data: str,
    ) -> int:
        """
        Запись кредитной истории для клиента по номеру телефона в сервис данных.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Код ответа от сервера данных (201 - успешная запись)
        """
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
            await self.kafka_producer.send(message=body)
            return status.HTTP_201_CREATED
        except Exception as err:
            # Возвращаем OK несмотря на ошибку отправки
            status_code = status.HTTP_200_OK
            msg = (
                "Не удалось отправить данные пользователя - произошла ошибка "
                + f"при подключении к серверу данных: {err}"
            )

            logger.error(
                f"{endpoint_data} phone_number={phone_number.phone_number} "
                + f"status={status_code} msg={msg}"
            )
            return status_code

    def get_client_data_by_phone(
        self,
        phone_number: str,
        endpoint_data: str,
    ) -> tuple[int, UserDataSchema | None, list[HistorySchema] | None]:
        """
        Получение данных профиля клиента и его кредитной истории из сервиса данных.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Статус запроса, профиль клиента, список кредитной истории.
        """
        address = self.settings.base_url + f"/api/user-data?phone={phone_number}"
        try:
            response = self.session.get(url=address, timeout=self.settings.timeout)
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
