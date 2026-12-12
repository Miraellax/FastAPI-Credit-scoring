from collections.abc import AsyncGenerator, Callable
from contextlib import _AsyncGeneratorContextManager, asynccontextmanager
from logging import ERROR, FileHandler, StreamHandler, basicConfig
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.api.products.router import router as router_products
from src.app.api.user_data.router import router as router_user_data
from src.app.api.user_data.storage.repository import (
    get_db,
    get_history_repository,
    get_profile_repository,
)
from src.app.database import engine
from src.app.kafka_consumer import KafkaConsumer, get_kafka_config
from src.app.monitoring.metrics import metrics_middleware
from src.app.monitoring.metrics import router as router_metrics
from src.app.monitoring.tracing import (
    instrument_fastapi,
    instrument_httpx,
    instrument_kafka,
    instrument_sqlalchemy,
    setup_telemetry,
)

# Инициализация сборки трейсов
setup_telemetry()
instrument_httpx()
instrument_sqlalchemy(engine.sync_engine)
instrument_kafka()

basicConfig(
    level=ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        FileHandler("log.log", encoding="utf-8"),
        StreamHandler(),
    ],
)


def as_context[T, **P](
    callable: Callable[P, AsyncGenerator[T, Any]], *args: P.args, **kwargs: P.kwargs
) -> _AsyncGeneratorContextManager[T]:
    """
    Обертка для разрешения зависимостей методов.
    """
    return asynccontextmanager(callable)(*args, **kwargs)


@asynccontextmanager
async def lifespan(_app: FastAPI):  # type: ignore[no-untyped-def]
    async with (
        as_context(get_db) as db,
        as_context(get_history_repository, db=db) as history_repository,
        as_context(get_profile_repository, db=db) as client_repository,
    ):
        kafka_consumer = KafkaConsumer(
            kafka_config=get_kafka_config(),
            history_repository=history_repository,
            client_repository=client_repository,
        )
        await kafka_consumer.start()

        yield

        await kafka_consumer.stop()


app = FastAPI(lifespan=lifespan)

# Инициализация сборки трейсов FastAPI
instrument_fastapi(app)

app.include_router(router_products)
app.include_router(router_user_data)

# Middleware и эндпоинт для сбора метрик
app.add_middleware(BaseHTTPMiddleware, metrics_middleware)
app.include_router(router_metrics)


@app.get("/health", tags=["Health"])
def health_check() -> JSONResponse:
    return JSONResponse(content={"status": "ok"})


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
