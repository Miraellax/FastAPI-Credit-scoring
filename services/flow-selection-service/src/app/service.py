import uvicorn
from fastapi import FastAPI

from .api.products.router import router as router_products

app = FastAPI()

app.include_router(router_products)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=80)
