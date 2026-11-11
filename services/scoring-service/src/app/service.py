import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware

from .api.scoring.router import router as router_scoring
from .kafka_producer import KafkaProducer, get_kafka_config
from .monitoring.metrics import metrics_middleware
from .monitoring.metrics import router as router_metrics
from .monitoring.tracing import (
    instrument_fastapi,
    instrument_httpx,
    instrument_kafka,
    setup_telemetry,
)

# Инициализация сборки трейсов
setup_telemetry()
instrument_httpx()
instrument_kafka()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        logging.FileHandler("log.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


@asynccontextmanager
async def lifespan(_app: FastAPI):  # type: ignore[no-untyped-def]
    _app.state.kafka_producer = KafkaProducer(kafka_config=get_kafka_config())
    await _app.state.kafka_producer.start()

    yield

    await _app.state.kafka_producer.stop()


app = FastAPI(lifespan=lifespan)

# Инициализация сборки трейсов FastAPI
instrument_fastapi(app)

app.include_router(router_scoring)

# Middleware и эндпоинт для сбора метрик
app.add_middleware(BaseHTTPMiddleware, metrics_middleware)
app.include_router(router_metrics)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
