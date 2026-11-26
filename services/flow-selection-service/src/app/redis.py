import logging

from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import ExponentialBackoff

from src.app.api.products.domain.schema import RedisSettings

logger = logging.getLogger(__name__)


class RedisConnection:
    redis = None

    def __init__(self, config: RedisSettings) -> None:
        redis_retry = Retry(
            backoff=ExponentialBackoff(config.retries_delay),
            retries=config.retries_max_attempts,
        )

        self.config = config
        self.redis = Redis(
            host=self.config.host,
            port=self.config.port,
            password=self.config.password,
            db=0,
            decode_responses=True,
            socket_timeout=config.timeout,
            retry=redis_retry,
        )
        self.cache_ttl = self.config.cache_ttl
        self.key_prefix = self.config.key_prefix

    async def close(self) -> None:
        if self.redis:
            try:
                await self.redis.close()
            except Exception as err:
                msg = f"Не удалось закрыть подключение к Redis: {err}"
                logger.error(msg)
                return

    async def get_cache(self, key: str) -> bytes | str | None:
        if self.redis is None:
            msg = "Подключение к Redis не инициализировано"
            logger.error(msg)
            return None
        try:
            return await self.redis.get(f"{self.key_prefix}{key}")
        except Exception as err:
            msg = f"Не удалось создать подключение к Redis: {err}"
            logger.error(msg)
            return None

    async def set_cache(self, key: str, value: str) -> None:
        if self.redis is None:
            msg = "Подключение к Redis не инициализировано"
            logger.error(msg)
            return

        try:
            await self.redis.set(f"{self.key_prefix}{key}", value)
        except Exception as err:
            msg = f"Не удалось создать подключение к Redis: {err}"
            logger.error(msg)
            return
