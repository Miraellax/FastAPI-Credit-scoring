from typing import Literal

import pytest
from requests import Session
from fastapi import HTTPException

from app.api.products.schema import FlowType, DataServiceSettings
from app.api.products.schema import PhoneNumber as PhoneNumberSchema
from app.api.products.service import (
    get_flow_resolver,
    get_get_flow_products,
    get_data_service_config,
    get_products,
    get_user_data_session,
)
import app.api.products.service
from app.api.products.service import json


def test_get_user_data_session():
    settings = DataServiceSettings(
        base_url="127.0.0.1:80", timeout=1, retries_max_attempts=2, retries_delay=1
    )
    session = get_user_data_session(settings=settings)

    assert isinstance(session, Session)


@pytest.mark.parametrize(
    "status_code, expected",
    (
        pytest.param(
            200,
            FlowType.REPEATER,
            id="repeater",
        ),
        pytest.param(
            404,
            FlowType.PIONEER,
            id="pioneer",
        ),
    ),
)
def test_resolve_flow_successful_post_client(
    status_code: Literal[200] | Literal[404],
    expected: FlowType | FlowType,
    get_mock_data_service_settings: DataServiceSettings,
    get_mock_user_data_create: app.api.products.service.UserDataCreateSchema,
    monkeypatch: pytest.MonkeyPatch,
):
    def mock_check_client_by_number(*args, **kwargs):
        return status_code

    def mock_post_client(*args, **kwargs):
        return 201

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_data_service_settings, user_data_session=None
    )

    result = resolve_flow(get_mock_user_data_create, None)

    assert result is expected


def test_resolve_flow_post_client_service_unavailable(
    get_mock_data_service_settings: DataServiceSettings,
    get_mock_user_data_create: app.api.products.service.UserDataCreateSchema,
    monkeypatch: pytest.MonkeyPatch,
):
    def mock_check_client_by_number(*args, **kwargs):
        return 404

    def mock_post_client(*args, **kwargs):
        return 500

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_data_service_settings, user_data_session=None
    )

    with pytest.raises(HTTPException):
        resolve_flow(get_mock_user_data_create, None)


def test_resolve_flow_check_client_service_unavailable(
    get_mock_data_service_settings: DataServiceSettings,
    get_mock_user_data_create: app.api.products.service.UserDataCreateSchema,
    monkeypatch: pytest.MonkeyPatch,
):
    def mock_check_client_by_number(*args, **kwargs):
        return 500

    def mock_post_client(*args, **kwargs):
        return 500

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_data_service_settings, user_data_session=None
    )

    with pytest.raises(HTTPException):
        resolve_flow(get_mock_user_data_create, None)


@pytest.mark.asyncio
async def test_get_products_pioneer_redis_successful(
    get_mock_data_service_settings: DataServiceSettings,
    mock_pioneer_product_redis_response: str,
):
    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return mock_pioneer_product_redis_response

    result = await get_products(
        flow_type=FlowType.PIONEER,
        user_data_settings=get_mock_data_service_settings,
        user_data_session=None,
        redis_connection=MockRedisConnection(),
        endpoint_data=None,
    )

    assert result is not None
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_products_repeater_redis_successful(
    get_mock_data_service_settings: DataServiceSettings,
    mock_repeater_product_redis_response: str,
):
    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return mock_repeater_product_redis_response

    result = await get_products(
        flow_type=FlowType.REPEATER,
        user_data_settings=get_mock_data_service_settings,
        user_data_session=None,
        redis_connection=MockRedisConnection(),
        endpoint_data=None,
    )

    assert result is not None
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_products_pioneer_db_successful(
    get_mock_data_service_settings: DataServiceSettings,
    mock_pioneer_product_db_response: str,
):
    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return None

        async def set_cache(*args, **kwargs):
            return None

    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return self

        def json(self):
            return json.loads(mock_pioneer_product_db_response)

    result = await get_products(
        flow_type=FlowType.PIONEER,
        user_data_settings=get_mock_data_service_settings,
        user_data_session=MockUserDataSession(),
        redis_connection=MockRedisConnection(),
        endpoint_data=None,
    )

    assert result is not None
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_products_repeater_db_successful(
    get_mock_data_service_settings: DataServiceSettings,
    mock_repeater_product_db_response: str,
):
    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return None

        async def set_cache(*args, **kwargs):
            return None

    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return self

        def json(self):
            return json.loads(mock_repeater_product_db_response)

    result = await get_products(
        flow_type=FlowType.REPEATER,
        user_data_settings=get_mock_data_service_settings,
        user_data_session=MockUserDataSession(),
        redis_connection=MockRedisConnection(),
        endpoint_data=None,
    )

    assert result is not None
    assert len(result) == 3
