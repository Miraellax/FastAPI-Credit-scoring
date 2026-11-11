import time
from collections.abc import Awaitable, Callable

from fastapi import APIRouter, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

router = APIRouter(prefix="/metrics", tags=["Metrics"])


REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests count", ["method", "endpoint", "status"]
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Request duration in seconds",
    ["method", "endpoint"],
)


async def metrics_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """
    Middleware для сбора метрик HTTP запросов к сервису.
    Собирает данные о количестве запросов (метод, путь запроса и статус выполнения) и \
    о длительности выполнения запросов (метод, путь, время в секундах).

    Args:
        request (Request): Объект FastAPI запроса.
        call_next (_type_): Следующий middleware объект.
    """
    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=str(response.status_code),
    ).inc()
    REQUEST_DURATION.labels(
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)
    return response


@router.get("")
async def metrics() -> Response:
    """
    Получение метрик сервиса для Prometheus.
    """
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
