from contextlib import asynccontextmanager
from logging import INFO, FileHandler, StreamHandler, basicConfig

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.app.api.scoring.router import router as router_scoring
from src.app.kafka_producer import KafkaProducer, get_kafka_config

basicConfig(
    level=INFO,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        FileHandler("log.log", encoding="utf-8"),
        StreamHandler(),
    ],
)


@asynccontextmanager
async def lifespan(_app: FastAPI):  # type: ignore[no-untyped-def]

    kafka_producer = KafkaProducer(kafka_config=get_kafka_config())
    _app.state.kafka_producer = kafka_producer

    await kafka_producer.start()

    yield

    await kafka_producer.stop()


app = FastAPI(lifespan=lifespan)

app.include_router(router_scoring)


@app.get("/health", tags=["Health"])
def health_check() -> JSONResponse:
    return JSONResponse(content={"status": "ok"})


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
