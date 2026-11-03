FROM python:3.13.15

WORKDIR /app

RUN pip install poetry

COPY poetry.lock pyproject.toml ./

RUN poetry install

COPY ./src ./src
COPY ./alembic ./alembic
COPY config.yaml ./
COPY alembic.ini ./

CMD ["poetry", "run", "uvicorn", "src.app.service:app", "--host", "0.0.0.0", "--port", "8002"]