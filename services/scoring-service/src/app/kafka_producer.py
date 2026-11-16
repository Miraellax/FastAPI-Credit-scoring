import json
from logging import getLogger
from typing import Any

import yaml
from aiokafka import AIOKafkaProducer  # type: ignore[import-untyped]
from aiokafka.errors import KafkaConnectionError  # type: ignore[import-untyped]

from src.app.api.scoring.domain.schema import KafkaSettings

logger = getLogger(__name__)


def get_kafka_config() -> KafkaSettings:
    """
    Чтение файла конфигурации для Kafka.

    Returns:
        Схема конфигурации с параметрами и настройками.
    """
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return KafkaSettings(
            bootstrap_server=config["kafka"]["bootstrap_server"],
            topic=config["kafka"]["topic"],
        )


class KafkaProducer:
    """
    Класс продъюсера Kafka для отправки сообщений и логирования ошибок.
    Отправляет данные профиля и кредитной истории клиента в сервис данных для записи.
    """

    def __init__(self, kafka_config: KafkaSettings) -> None:
        """
        Инициализация продъюсера с переданными настройками.

        Args:
            kafka_config (KafkaSettings): Конфигурация для подключения к Kafka.
        """
        self._producer = AIOKafkaProducer(
            bootstrap_servers=kafka_config.bootstrap_server,
        )
        self.topic = kafka_config.topic
        self.version = 1

    async def start(self) -> None:
        """
        Запуск продъюсера и создание подключения к сервису Kafka.
        """
        try:
            await self._producer.start()
        except KafkaConnectionError as err:
            msg = f"Не удалось создать подключение к Kafka: {err}"

            logger.error(msg)
            raise

    async def send(self, message: dict[str, Any]) -> None:
        """
        Отправка сообщения для записи сервису данных.
        Ключом сообщения назначается переданный номер телефона клиента.

        Args:
            message (dict[str, Any]): Тело запроса с данными профиля \
                и кредитной истории в формате JSON.
        """
        try:
            message["version"] = self.version
            key = json.dumps(message["phone"]["phone_number"]).encode("utf-8")
            value = json.dumps(message).encode("utf-8")

            await self._producer.send_and_wait(self.topic, value=value, key=key)
        except Exception as err:
            msg = f"Произошла ошибка при отправке сообщения: {err}"

            logger.error(msg)
            raise

    async def stop(self) -> None:
        """
        Завершение работы продъюсера.
        """
        await self._producer.stop()
