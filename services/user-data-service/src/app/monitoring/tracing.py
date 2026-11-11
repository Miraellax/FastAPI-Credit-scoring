from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.aiokafka import AIOKafkaInstrumentor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPX2ClientInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from sqlalchemy import Engine


def setup_telemetry(service_name: str = "user-data-service") -> None:
    """
    Инициализация трейсинга с Jaeger.
    """
    resource = Resource.create(attributes={SERVICE_NAME: service_name})

    provider = TracerProvider(resource=resource)
    otlp_exporter = OTLPSpanExporter("http://jaeger:4317")
    provider.add_span_processor(
        BatchSpanProcessor(
            span_exporter=otlp_exporter,
            max_queue_size=2048,
            max_export_batch_size=512,
            schedule_delay_millis=5000,
        )
    )
    trace.set_tracer_provider(provider)


def instrument_fastapi(app: FastAPI) -> None:
    """Инструментация FastAPI приложения для автоматического трейсинга."""
    FastAPIInstrumentor.instrument_app(app)


def instrument_httpx() -> None:
    """Инструментация httpx2 клиента для трейсинга HTTP запросов."""
    HTTPX2ClientInstrumentor().instrument()


def instrument_sqlalchemy(sync_engine: Engine) -> None:
    """
    Инструментация SQLAlchemy клиента для трейсинга запросов к Postgres.
    """
    SQLAlchemyInstrumentor().instrument(engine=sync_engine)


def instrument_kafka() -> None:
    """Инструментация Kafka клиента для трейсинга консъюмера Kafka."""
    AIOKafkaInstrumentor().instrument()


def get_tracer() -> trace.Tracer:
    """Получить tracer для ручного создания spans."""
    return trace.get_tracer(__name__)
