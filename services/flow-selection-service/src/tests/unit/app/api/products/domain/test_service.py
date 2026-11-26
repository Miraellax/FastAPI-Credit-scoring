from fastapi import HTTPException

import pytest
import json
from requests.exceptions import RetryError

from src.app.api.products.domain.schema import FlowType, Settings
from src.app.api.products.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.products.domain.service import (
    get_flow_resolver,
    get_get_flow_products,
)
from src.app.api.products.storage.repository import (
    ProfileRepository,
    ProductRepository,
)


@pytest.mark.asyncio
async def test_resolve_flow_check_profile_service_unavailable():
    class MockRepository(ProfileRepository):
        async def check_profile_exists_by_phone(self, *args, **kwargs):
            raise RetryError()

    phone = PhoneNumberSchema(root="70123456789")

    resolve_flow = get_flow_resolver(profile_repository=MockRepository())

    with pytest.raises(HTTPException):
        await resolve_flow(phone, "")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(FlowType.REPEATER, 3, id="repeater"),
        pytest.param(FlowType.PIONEER, 3, id="pioneer"),
    ),
)
async def test_get_products_redis_successful(
    get_mock_settings,
    mock_pioneer_product_redis_response,
    mock_repeater_product_db,
    mock_pioneer_product_db,
    flow_type,
    expected,
):
    class MockRepository(ProductRepository):
        async def get_all_products(self, *args, **kwargs):
            if flow_type == "repeater":
                return mock_repeater_product_db
            return mock_pioneer_product_db

    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return mock_pioneer_product_redis_response

    get_flow_products = get_get_flow_products(product_repository=MockRepository())

    result = await get_flow_products(
        flow_type,
        MockRedisConnection(),
        "",
    )

    assert result is not None
    assert len(result) == 3


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(FlowType.REPEATER, 3, id="repeater"),
        pytest.param(FlowType.PIONEER, 3, id="pioneer"),
    ),
)
async def test_get_products_db_successful(
    mock_repeater_product_db, mock_pioneer_product_db, flow_type, expected
):
    class MockRepository(ProductRepository):
        async def get_all_products(self, *args, **kwargs):
            if flow_type == "repeater":
                return mock_repeater_product_db
            return mock_pioneer_product_db

    class MockRedisConnection:
        async def get_cache(*args, **kwargs):
            return None

        async def set_cache(*args, **kwargs):
            return None

    get_flow_products = get_get_flow_products(product_repository=MockRepository())

    result = await get_flow_products(
        flow_type,
        MockRedisConnection(),
        "",
    )

    assert result is not None
    assert len(result) == 3
