from logging import ERROR, FileHandler, StreamHandler, basicConfig

import uvicorn
from fastapi import FastAPI

from src.app.api.products.router import router as router_products

basicConfig(
    level=ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
    handlers=[
        FileHandler("log.log", encoding="utf-8"),
        StreamHandler(),
    ],
)

app = FastAPI()

app.include_router(router_products)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
