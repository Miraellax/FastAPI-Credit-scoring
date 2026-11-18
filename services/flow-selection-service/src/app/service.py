from contextlib import asynccontextmanager
from logging import ERROR, FileHandler, StreamHandler, basicConfig

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.app.api.products.domain.service import get_redis_config
from src.app.api.products.router import router as router_products
from src.app.redis import RedisConnection

basicConfig(
    level=ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        FileHandler("log.log", encoding="utf-8"),
        StreamHandler(),
    ],
)


@asynccontextmanager
async def lifespan(_app: FastAPI):  # type: ignore[no-untyped-def]
    _app.state.redis_connection = RedisConnection(config=get_redis_config())

    yield

    await _app.state.redis_connection.close()


app = FastAPI(lifespan=lifespan)

app.include_router(router_products)


@app.get("/health", tags=["Health"])
def health_check() -> JSONResponse:
    return JSONResponse(content={"status": "ok"})


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
