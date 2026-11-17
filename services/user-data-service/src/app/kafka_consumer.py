import asyncio
import json
from logging import getLogger

import yaml
from aiokafka import AIOKafkaConsumer, ConsumerRecord
from aiokafka.errors import KafkaConnectionError

from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import KafkaSettings, PutUserDataRequest
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import (
    UserDataEditable as UserDataEditableSchema,
)
from src.app.api.user_data.domain.service import (
    post_history_data,
    post_profile_data,
)
from src.app.api.user_data.storage.repository.base_repository import (
    HistoryRepository,
    ProfileRepository,
)

logger = getLogger(__name__)


def get_kafka_config() -> KafkaSettings:
    """
    Чтение файла конфигурации для Kafka.

    Returns:
        KafkaSettings: Схема конфигурации с параметрами и настройками.
    """
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return KafkaSettings(
            bootstrap_server=config["kafka"]["bootstrap_server"],
            topic=config["kafka"]["topic"],
            consumer_group=config["kafka"]["consumer_group"],
        )


class KafkaConsumer:
    """
    Класс консъюмера Kafka для чтения сообщений и логирования ошибок.
    Обрабатывает сообщения с данными для записи сервисом данных.
    """

    def __init__(
        self,
        kafka_config: KafkaSettings,
        client_repository: ProfileRepository,
        history_repository: HistoryRepository,
    ):
        """
        Инициализация консъюмера с переданными настройками.
        """
        self._consumer = AIOKafkaConsumer(
            kafka_config.topic,
            bootstrap_servers=kafka_config.bootstrap_server,
            group_id=kafka_config.consumer_group,
            enable_auto_commit=False,
        )
        self.client_repository = client_repository
        self.history_repository = history_repository
        self.version = 1

    async def start(self) -> None:
        """
        Запуск консъюмера для чтения всех приходящих в топик сообщений.
        """
        try:
            await self._consumer.start()
        except KafkaConnectionError as err:
            msg = f"Не удалось создать подключение к Kafka: {err}"

            logger.error(msg)
            return
        asyncio.create_task(self.consume())  # noqa: RUF006

    async def consume(self) -> None:
        """
        Чтение сообщения для обработки события создания профиля и кредитной истории.
        """
        async for message in self._consumer:
            try:
                await self._process_message(message)
            except Exception as err:
                msg = f"Произошла ошибка при обработке сообщения: {err}"

                logger.error(msg)
            await self._consumer.commit()

    async def _post_profile(
        self,
        phone: PhoneNumberSchema,
        profile: UserDataEditableSchema,
        message_key: str | None,
        message_topic: str,
    ) -> UserDataSchema | None:
        """
        Сохранение профиля нового клиента сервисом данных.

        Args:
            message_key (str | None): Ключ сообщения для логирования.
            message_topic (str): Топик сообщения для логирования.
        """
        new_client = await post_profile_data(self.client_repository, profile, phone)
        logger.info(
            f"key={message_key}, "
            + f"topic={message_topic}, Создан клиент: "
            + f"phone_number={new_client.phone.root}, "
            + f"id={new_client.id}"
        )

        return new_client

    async def _post_history(
        self,
        client: UserDataSchema | None,
        history: HistorySchema,
        message_key: str | None,
        message_topic: str,
    ) -> HistorySchema:
        """
        Сохранение новой истории клиента сервисом данных.

        Args:
            message_key (str | None): Ключ сообщения для логирования.
            message_topic (str): Топик сообщения для логирования.
        """
        # Создание кредитной истории
        if client is not None:
            new_history = await post_history_data(
                self.history_repository,
                client.id,
                history,
            )
            logger.info(
                f"key={message_key}, "
                + f"topic={message_topic}, Создана история: "
                + f"phone_number={client.phone.root}, "
                + f"loan_id={new_history.loan_id}"
            )
            return new_history
        raise ValueError("Не передан профиль владельца для создания кредитной истории.")

    async def _process_message(self, message: ConsumerRecord) -> None:
        """
        Валидация и сохранение сервисом данных полученного сообщения.
        Обрабатываются только задачи сохранения данных, задачи обновления игнорируются.
        ```

        Args:
            message (ConsumerRecord): Тело запроса с данными профиля, кредитной истории.
        """
        if message.value is not None:
            # Проверка версии схемы
            body = json.loads(message.value)
            if version := body.pop("version", None) == self.version:
                try:
                    body = PutUserDataRequest.model_validate(body)
                    # Проверка существования клиента в БД (только создаем новых)
                    existing_profile = (
                        await self.client_repository.get_profile_data_by_phone(
                            phone=body.phone.root
                        )
                    )
                    new_profile = None

                    if body.profile is not None and existing_profile is None:
                        # Создание профиля клиента
                        new_profile = await self._post_profile(
                            phone=body.phone,
                            profile=body.profile,
                            message_key=message.key,
                            message_topic=message.topic,
                        )

                    if body.loan_entry is not None:
                        loan_entry = HistorySchema.model_validate(body.loan_entry)
                        # Проверка существования истории в БД (только создаем новые)
                        existing_history = (
                            await self.history_repository.get_history_by_id(
                                loan_id=body.loan_entry.loan_id,
                            )
                        )
                        if existing_history is None:
                            await self._post_history(
                                client=existing_profile
                                if existing_profile is not None
                                else new_profile,
                                history=loan_entry,
                                message_key=message.key,
                                message_topic=message.topic,
                            )
                except Exception as err:
                    logger.error(
                        f"key={message.key}, "
                        + f"topic={message.topic}, "
                        + f"value={message.value}, "
                        + f"Ошибка обработки сообщения: {err}"
                    )
            else:
                logger.error(
                    f"key={message.key}, "
                    + f"topic={message.topic}, "
                    + f"value={message.value}, "
                    + f"Версия сообщения ({version}) не совпадает "
                    + f"с версией консъюмера ({self.version})"
                )

    async def stop(self) -> None:
        """
        Завершение работы Kafka консъюмера.
        """
        await self._consumer.stop()
