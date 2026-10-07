import uvicorn
from fastapi import FastAPI

from .api.scoring.router import router as router_scoring

app = FastAPI()

app.include_router(router_scoring)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=80)
