import logging

import uvicorn
from fastapi import FastAPI

from .api.user_data.router import router as router_user_data

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        logging.FileHandler("log.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

app = FastAPI()

app.include_router(router_user_data)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
