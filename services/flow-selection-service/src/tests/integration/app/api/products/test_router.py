import pytest
import json
from fastapi import status, Response
from requests.exceptions import RetryError

from src.app.api.products.domain.schema import FlowType
from src.app.service import app
from src.app.api.products.storage.repository import get_data_service_config
from src.app.api.products.storage.repository import get_user_data_session, get_client_repository, get_product_repository
from src.app.api.products.storage.repository.data_service_repository import DataServiceClientRepository, DataServiceProductRepository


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
    mock_get_user_data_response
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return Response(
                content=json.dumps(mock_get_user_data_response),
                status_code=check_user_status,
            )

        def put(self, *args, **kwargs):
            return Response(content="{}", status_code=201)

    async def mock_get_client_repository():
        yield DataServiceClientRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )
    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    body = {
        "phone": {
            "phone_number": "70123456789"
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_client_repository] = mock_get_client_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["flow_type"] == expected_flow_type.value
    assert len(response.json()["available_products"]) == expected_product_length


def test_post_get_products_service_unavailable_get_client(
    test_client, get_mock_settings
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    body = {
        "phone": {
            "phone_number": "70123456789"
        }
    }
    async def mock_get_client_repository():
        yield DataServiceClientRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )
    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=MockUserDataServiceSession(), settings=get_mock_settings
        )

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_client_repository] = mock_get_client_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 500


def test_post_get_products_unproccesable_input(test_client, get_mock_settings):
    async def mock_get_client_repository():
        yield DataServiceClientRepository(
            session=None, settings=get_mock_settings
        )
    async def mock_get_product_repository():
        yield DataServiceProductRepository(
            session=None, settings=get_mock_settings
        )

    body = {
        "phone": {
            "phone_number": "aboba"
        }
    }
    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_client_repository] = mock_get_client_repository
    app.dependency_overrides[get_product_repository] = mock_get_product_repository

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
