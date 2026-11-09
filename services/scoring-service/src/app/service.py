import logging

import uvicorn
from fastapi import FastAPI

from .api.scoring.router import router as router_scoring

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        logging.FileHandler("log.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

app = FastAPI()

app.include_router(router_scoring)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
