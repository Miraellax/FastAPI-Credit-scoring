import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from .api.products.router import router as router_products
from .api.products.service import get_redis_config
from .redis import RedisConnection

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
    _app.state.redis_connection = RedisConnection(config=get_redis_config())

    yield

    await _app.state.redis_connection.close()


app = FastAPI(lifespan=lifespan)

app.include_router(router_products)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
