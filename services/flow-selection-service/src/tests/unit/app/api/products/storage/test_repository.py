import pytest
from fastapi import Response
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
async def test_get_all_products(get_mock_settings, flow_type, expected):
    mock_repository = DataServiceProductRepository(
        settings=get_mock_settings, session=None
    )

    result = await mock_repository.get_all_products(flow_type.value)

    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_all_products_unknown_type(get_mock_settings):
    mock_repository = DataServiceProductRepository(
        settings=get_mock_settings, session=None
    )

    with pytest.raises(TypeError):
        await mock_repository.get_all_products("unknown")
