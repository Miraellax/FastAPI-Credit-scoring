import pytest
import json
from fastapi import status, Response
from requests.exceptions import RetryError
from starlette.testclient import TestClient
from fakeredis import FakeAsyncRedis

from app.api.products.schema import FlowType
from app.service import app
import app.service as app_service
from app.service import RedisConnection as app_RedisConnection
from app.api.products.service import get_data_service_config, get_user_data_session
from app.api.products.schema import DataServiceSettings


@pytest.mark.parametrize(
    "check_user_status, expected_flow_type, expected_product_length",
    (
        pytest.param(200, FlowType.REPEATER, 3, id="repeater"),
        pytest.param(404, FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_post_get_products_successful_redis_available_empty(
    test_client: TestClient,
    check_user_status: int,
    expected_flow_type: FlowType,
    expected_product_length: int,
    get_mock_data_service_settings: DataServiceSettings,
    mock_repeater_product_db_response,
    get_mock_redis_settings,
    monkeypatch: pytest.MonkeyPatch,
):
    class MockUserDataServiceSession:
        status_code = check_user_status

        def get(self, *args, **kwargs):
            return self

        def json(self, *args, **kwargs):
            return json.loads(mock_repeater_product_db_response)

        def put(self, *args, **kwargs):
            return Response(content="{}", status_code=201)

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )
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
    test_client: TestClient,
    check_user_status: int,
    expected_flow_type: FlowType,
    expected_product_length: int,
    get_mock_data_service_settings: DataServiceSettings,
    mock_repeater_product_db_response: str,
    mock_repeater_product_redis_response: str,
    get_mock_redis_settings,
    monkeypatch: pytest.MonkeyPatch,
):
    class MockUserDataServiceSession:
        status_code = check_user_status

        def get(self, *args, **kwargs):
            return self

        def json(self, *args, **kwargs):
            return json.loads(mock_repeater_product_db_response)

        def put(self, *args, **kwargs):
            return Response(content="{}", status_code=201)

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )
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
    test_client: TestClient,
    check_user_status: int,
    expected_flow_type: FlowType,
    expected_product_length: int,
    get_mock_data_service_settings: DataServiceSettings,
    mock_repeater_product_db_response,
    get_mock_redis_settings,
    monkeypatch: pytest.MonkeyPatch,
):
    class MockUserDataServiceSession:
        status_code = check_user_status

        def get(self, *args, **kwargs):
            return self

        def json(self, *args, **kwargs):
            return json.loads(mock_repeater_product_db_response)

        def put(self, *args, **kwargs):
            return Response(content="{}", status_code=201)

    class MockUnavailableRedis:
        def __init__(self, *args, **kwargs):
            return

        def start(self, *args, **kwargs):
            return

        def close(self, *args, **kwargs):
            return

        def get(self, *args, **kwargs):
            raise RetryError

        def set(self, *args, **kwargs):
            raise RetryError

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )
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


def test_post_get_products_service_unavailable_get_client(
    test_client, get_mock_data_service_settings
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 500


def test_post_get_products_service_unavailable_put_pioneer(
    test_client, get_mock_data_service_settings, mock_get_user_data_response
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return Response(
                content=json.dumps(mock_get_user_data_response), status_code=404
            )

        def put(self, *args, **kwargs):
            raise RetryError()

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 502


def test_post_get_products_unproccesable_input(
    test_client, get_mock_data_service_settings
):
    app.dependency_overrides[get_data_service_config] = lambda: (
        get_mock_data_service_settings
    )

    body = {
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "aboba"},
        }
    }

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
