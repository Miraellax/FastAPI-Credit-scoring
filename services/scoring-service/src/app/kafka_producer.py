import json
import logging
from typing import Any

import yaml
from aiokafka import AIOKafkaProducer  # type: ignore[import-untyped]
from aiokafka.errors import KafkaConnectionError  # type: ignore[import-untyped]

from .api.scoring.schema import KafkaSettings

logger = logging.getLogger(__name__)


def get_kafka_config() -> KafkaSettings:
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return KafkaSettings(
            kafka_bootstrap_server=config["kafka"]["bootstrap_server"],
            kafka_topics=config["kafka"]["topics"],
        )


class KafkaProducer:
    def __init__(self, kafka_config: KafkaSettings) -> None:
        self._producer = AIOKafkaProducer(
            bootstrap_servers=kafka_config.kafka_bootstrap_server,
        )
        self.version = 1

    async def start(self) -> None:
        try:
            await self._producer.start()
        except KafkaConnectionError as err:
            msg = f"Не удалось создать подключение к Kafka: {err}"

            logger.error(msg)
            raise

    async def send(self, topic: str, message: dict[str, Any]) -> None:
        try:
            message["version"] = self.version
            key = json.dumps(message["phone"]["phone_number"]).encode("utf-8")
            value = json.dumps(message).encode("utf-8")

            await self._producer.send_and_wait(topic, value=value, key=key)
        except Exception as err:
            msg = f"Произошла ошибка при отправке сообщения: {err}"

            logger.error(msg)
            raise

    async def stop(self) -> None:
        await self._producer.stop()
