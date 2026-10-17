import asyncio
import json
import logging

import yaml
from aiokafka import AIOKafkaConsumer, ConsumerRecord  # type: ignore[import-untyped]
from aiokafka.errors import KafkaConnectionError  # type: ignore[import-untyped]

from .api.user_data.dao import get_client_data_by_number, get_history_by_id
from .api.user_data.schema import History as HistorySchema
from .api.user_data.schema import KafkaSettings, PutUserDataRequest
from .api.user_data.service import get_post_history_data, get_post_profile_data
from .database import get_db_clients_connection, get_db_histories_connection

logger = logging.getLogger(__name__)


def get_kafka_config() -> KafkaSettings:
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return KafkaSettings(
            kafka_bootstrap_server=config["kafka"]["bootstrap_server"],
            kafka_topics=config["kafka"]["topics"],
            kafka_consumer_group=config["kafka"]["consumer_group"],
        )


class KafkaConsumer:
    def __init__(self, kafka_config: KafkaSettings):
        self._consumer = AIOKafkaConsumer(
            *kafka_config.kafka_topics,
            bootstrap_servers=kafka_config.kafka_bootstrap_server,
            group_id=kafka_config.kafka_consumer_group,
            enable_auto_commit=False,
        )
        self.db_clients_connection = get_db_clients_connection()
        self.db_histories_connection = get_db_histories_connection()
        self.post_profile_data = get_post_profile_data(self.db_clients_connection)
        self.post_history_data = get_post_history_data(self.db_histories_connection)
        self.version = 1

    async def start(self) -> None:
        try:
            await self._consumer.start()
        except KafkaConnectionError as err:
            msg = f"Не удалось создать подключение к Kafka: {err}"

            logger.error(msg)
            raise
        asyncio.create_task(self.consume())  # noqa: RUF006

    async def consume(self) -> None:
        async for message in self._consumer:
            try:
                await self._process_message(message)
            except Exception as err:
                msg = f"Произошла ошибка при обработке сообщения: {err}"

                logger.error(msg)
            await self._consumer.commit()

    async def _process_message(self, message: ConsumerRecord) -> None:

        # Обработка только создания записей кредитной истории
        # и создания клиентов (без обновлений)
        if message.value is not None:
            # Проверка версии схемы
            body = json.loads(message.value)
            if version := body.pop("version", None) == self.version:
                try:
                    body = PutUserDataRequest.model_validate(body)
                    # Проверка существования клиента в БД по номеру телефона
                    existing_client = get_client_data_by_number(
                        db=self.db_clients_connection, phone_number=body.phone
                    )
                    new_client = None

                    if body.profile is not None and existing_client is None:
                        # Создание профиля клиента
                        new_client = self.post_profile_data(body.profile, body.phone)
                        logger.info(
                            f"key={message.key}, "
                            + f"topic={message.topic}, Создан клиент: "
                            + f"phone_number={new_client.phone.phone_number}, "
                            + f"id={new_client.id}"
                        )

                    if body.loan_entry is not None:
                        loan_entry = HistorySchema.model_validate(body.loan_entry)
                        # Проверка не существования истории в БД (только создаем новые)
                        existing_history = get_history_by_id(
                            db=self.db_histories_connection,
                            loan_id=body.loan_entry.loan_id,
                        )
                        if existing_history is None:
                            # Создание кредитной истории
                            if new_client is not None:
                                new_history = self.post_history_data(
                                    new_client.id, loan_entry
                                )
                                logger.info(
                                    f"key={message.key}, "
                                    + f"topic={message.topic}, Создана история: "
                                    + f"phone_number={new_client.phone.phone_number}, "
                                    + f"loan_id={new_history.loan_id}"
                                )
                            elif existing_client is not None:
                                new_history = self.post_history_data(
                                    existing_client.id, loan_entry
                                )
                                logger.info(
                                    f"key={message.key}, "
                                    + f"topic={message.topic}, Создана история: "
                                    + "phone_number="
                                    + f"{existing_client.phone.phone_number}, "
                                    + f"loan_id={new_history.loan_id}"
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
                    + f"с версией консьюмера ({self.version})"
                )

    async def stop(self) -> None:
        await self._consumer.stop()
