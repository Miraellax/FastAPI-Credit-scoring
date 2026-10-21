import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from .api.products.router import router as router_products
from .api.user_data.router import router as router_user_data
from .kafka_consumer import KafkaConsumer, get_kafka_config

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
    kafka_consumer = KafkaConsumer(kafka_config=get_kafka_config())
    await kafka_consumer.start()

    yield

    await kafka_consumer.stop()


app = FastAPI(lifespan=lifespan)

app.include_router(router_products)
app.include_router(router_user_data)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
