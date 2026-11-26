import pytest
import json
from httpx2 import Response
from fastapi import status
from requests.exceptions import RetryError


from src.app.service import RedisConnection as app_RedisConnection
from fakeredis import FakeAsyncRedis
from src.app.api.products.domain.schema import FlowType
from src.app import service as app_service
from src.app.service import app
from src.app.api.products.storage.repository import (
    get_data_service_config,
    get_user_data_session,
    get_profile_repository,
    get_product_repository,
)
from src.app.api.products.storage.repository.data_service_repository import (
    DataServiceProfileRepository,
    DataServiceProductRepository,
)


@pytest.mark.parametrize(
    "check_user_status, expected_flow_type, expected_product_length",
    (
        pytest.param(200, FlowType.REPEATER, 3, id="repeater"),
        pytest.param(404, FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_post_get_products_successful(
    test_client,
    check_user_status,
    expected_flow_type,
    expected_product_length,
    get_mock_settings,
    mock_repeater_product_db_response,
    mock_pioneer_product_db_response,
    get_mock_redis_settings,
    monkeypatch,
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            if expected_flow_type is FlowType.REPEATER:
                content = mock_repeater_product_db_response
            else:
                content = mock_pioneer_product_db_response
            return Response(
                content=content,
                status_code=check_user_status,
            )

    async def mock_get_profile_repository():
        yield DataServiceProfileRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    body = {"phone": "70123456789"}

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_profile_repository] = mock_get_profile_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    def fake_init(self, config) -> None:
        self.config = config
        self.redis = FakeAsyncRedis(
            host=self.config.host,
            port=self.config.port,
            password=self.config.password,
            db=0,
            decode_responses=True,
        )
        self.cache_ttl = self.config.cache_ttl

    monkeypatch.setattr(app_RedisConnection, "__init__", fake_init)
    monkeypatch.setattr(
        app_service, "get_redis_config", lambda: get_mock_redis_settings
    )

    with test_client as test_app:
        response = test_app.post("/api/products", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["flow_type"] == expected_flow_type.value
    assert len(response.json()["available_products"]) == expected_product_length


@pytest.mark.parametrize(
    "check_user_status, expected_flow_type, expected_product_length",
    (
        pytest.param(200, FlowType.REPEATER, 3, id="repeater"),
        pytest.param(404, FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_post_get_products_successful_redis_available_full(
    test_client,
    check_user_status,
    expected_flow_type,
    expected_product_length,
    get_mock_settings,
    mock_repeater_product_db_response,
    mock_pioneer_product_db_response,
    mock_repeater_product_redis_response,
    get_mock_redis_settings,
    monkeypatch,
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            if expected_flow_type is FlowType.REPEATER:
                content = mock_repeater_product_db_response
            else:
                content = mock_pioneer_product_db_response
            return Response(
                content=content,
                status_code=check_user_status,
            )

    async def mock_get_profile_repository():
        yield DataServiceProfileRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    body = {"phone": "70123456789"}

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_profile_repository] = mock_get_profile_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    def fake_init(self, config) -> None:
        self.config = config
        self.redis = FakeAsyncRedis(
            host=self.config.host,
            port=self.config.port,
            password=self.config.password,
            db=0,
            decode_responses=True,
        )
        self.cache_ttl = self.config.cache_ttl

        self.redis.set(
            f"products_{expected_flow_type.value}", mock_repeater_product_redis_response
        )

    monkeypatch.setattr(app_RedisConnection, "__init__", fake_init)
    monkeypatch.setattr(
        app_service, "get_redis_config", lambda: get_mock_redis_settings
    )

    with test_client as test_app:
        response = test_app.post("/api/products", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["flow_type"] == expected_flow_type.value
    assert len(response.json()["available_products"]) == expected_product_length


@pytest.mark.parametrize(
    "check_user_status, expected_flow_type, expected_product_length",
    (
        pytest.param(200, FlowType.REPEATER, 3, id="repeater"),
        pytest.param(404, FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_post_get_products_successful_redis_unavailable(
    test_client,
    check_user_status,
    expected_flow_type,
    expected_product_length,
    get_mock_settings,
    mock_repeater_product_db_response,
    mock_pioneer_product_db_response,
    get_mock_redis_settings,
    monkeypatch,
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            if expected_flow_type is FlowType.REPEATER:
                content = mock_repeater_product_db_response
            else:
                content = mock_pioneer_product_db_response
            return Response(
                content=content,
                status_code=check_user_status,
            )

    async def mock_get_profile_repository():
        yield DataServiceProfileRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    class MockUnavailableRedis:
        def __init__(self, *args, **kwargs):
            return

        def start(self, *args, **kwargs):
            return

        def close(self, *args, **kwargs):
            return

        async def get(self, *args, **kwargs):
            raise RetryError

        async def set(self, *args, **kwargs):
            raise RetryError

    body = {"phone": "70123456789"}

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_profile_repository] = mock_get_profile_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    def fake_init(self, config) -> None:
        self.config = config
        self.redis = MockUnavailableRedis()  # type: ignore[no-untyped-call]
        self.cache_ttl = self.config.cache_ttl

    monkeypatch.setattr(app_RedisConnection, "__init__", fake_init)
    monkeypatch.setattr(
        app_service, "get_redis_config", lambda: get_mock_redis_settings
    )

    with test_client as test_app:
        response = test_app.post("/api/products", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["flow_type"] == expected_flow_type.value
    assert len(response.json()["available_products"]) == expected_product_length


def test_post_get_products_services_unavailable(test_client, get_mock_settings):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    body = {"phone": "70123456789"}

    async def mock_get_profile_repository():
        yield DataServiceProfileRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_profile_repository] = mock_get_profile_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 500


def test_post_get_products_unproccesable_input(test_client, get_mock_settings):
    async def mock_get_profile_repository():
        yield DataServiceProfileRepository(session=None, settings=get_mock_settings)

    async def mock_get_product_repository():
        yield DataServiceProductRepository(session=None, settings=get_mock_settings)

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_profile_repository] = mock_get_profile_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": "aboba",
        }
    }

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
