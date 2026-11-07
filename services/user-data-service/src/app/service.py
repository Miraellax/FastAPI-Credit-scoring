import uvicorn
from fastapi import FastAPI

from .api.user_data.router import router as router_user_data

app = FastAPI()

app.include_router(router_user_data)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
