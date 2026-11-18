from pydantic import ValidationError
import pytest
from httpx2 import Response
from requests.exceptions import RetryError

from src.app.api.products.storage.repository.data_service_repository import (
    DataServiceProfileRepository,
    DataServiceProductRepository,
)
from src.app.api.products.domain.schema import FlowType


@pytest.mark.parametrize(
    "status_code, expected",
    (
        pytest.param(200, True, id="repeater"),
        pytest.param(404, False, id="pioneer"),
    ),
)
@pytest.mark.asyncio
async def test_check_profile_by_number_successful(
    get_mock_settings, status_code, expected
):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return Response(status_code=status_code)

    mock_repository = DataServiceProfileRepository(
        settings=get_mock_settings, session=MockUserDataSession()
    )

    result = await mock_repository.check_profile_exists_by_phone(
        phone_number="",
        endpoint_data=None,
    )

    assert result is expected


@pytest.mark.asyncio
async def test_check_profile_by_number_server_unavailable(get_mock_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    mock_repository = DataServiceProfileRepository(
        settings=get_mock_settings, session=MockUserDataSession()
    )

    with pytest.raises(RetryError):
        result = await mock_repository.check_profile_exists_by_phone(
            phone_number="",
            endpoint_data=None,
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(FlowType.REPEATER, 3, id="repeater"),
        pytest.param(FlowType.PIONEER, 3, id="pioneer"),
    ),
)
async def test_get_all_products(
    get_mock_settings,
    flow_type,
    expected,
    mock_repeater_product_db_response,
    mock_pioneer_product_db_response,
):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            if flow_type is FlowType.REPEATER:
                content = mock_repeater_product_db_response
            else:
                content = mock_pioneer_product_db_response

            return Response(status_code=200, content=content)

    mock_repository = DataServiceProductRepository(
        settings=get_mock_settings, session=MockUserDataSession()
    )

    result = await mock_repository.get_all_products(flow_type.value, "")

    assert len(result) == expected


@pytest.mark.asyncio
async def test_get_all_products_unknown_type(get_mock_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return None

    mock_repository = DataServiceProductRepository(
        settings=get_mock_settings, session=MockUserDataSession()
    )

    with pytest.raises(ValueError):
        await mock_repository.get_all_products("unknown", "")
