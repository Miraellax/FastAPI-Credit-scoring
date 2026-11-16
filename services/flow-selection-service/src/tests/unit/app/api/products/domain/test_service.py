from fastapi import HTTPException

import pytest
from requests import Session
from requests.exceptions import RetryError

from src.app.api.products.domain.schema import FlowType, Settings
from src.app.api.products.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.products.domain.service import (
    get_flow_resolver,
    get_get_flow_products,
)
from src.app.api.products.storage.repository import (
    ClientRepository,
    ProductRepository,
    get_user_data_session,
)


def test_get_user_data_session():
    settings = Settings(
        base_url="127.0.0.1:80", timeout=1, retries_max_attempts=2, retries_delay=1
    )
    session = get_user_data_session(settings=settings)

    assert isinstance(session, Session)


@pytest.mark.asyncio
async def test_resolve_flow_check_client_service_unavailable():
    class MockRepository(ClientRepository):
        async def check_client_exists_by_phone(self, *args, **kwargs):
            raise RetryError()

    phone = PhoneNumberSchema(phone_number="70123456789")

    resolve_flow = get_flow_resolver(client_repository=MockRepository())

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
async def test_get_flow_products(
    flow_type, expected, mock_repeater_product_db, mock_pioneer_product_db
):
    class MockRepository(ProductRepository):
        async def get_all_products(self, *args, **kwargs):
            if flow_type == "repeater":
                return mock_repeater_product_db
            return mock_pioneer_product_db

    get_flow_products = get_get_flow_products(product_repository=MockRepository())

    result = await get_flow_products(flow_type, "")

    assert len(result) == expected
