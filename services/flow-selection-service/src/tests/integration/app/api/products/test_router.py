import pytest
import json
from fastapi import status, Response, HTTPException
from requests.exceptions import RetryError

from app.api.products.schema import FlowType
from app.service import app
from app.api.products.service import get_data_service_config, get_user_data_session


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
    mock_get_user_data_response,
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return Response(
                content=json.dumps(mock_get_user_data_response),
                status_code=check_user_status,
            )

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

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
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
        "client": {
            "age": 10,
            "monthly_income": 10,
            "employment_type": "Full_time",
            "has_property": True,
            "phone": {"phone_number": "70123456789"},
        }
    }

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 500


def test_post_get_products_service_unavailable_put_pioneer(
    test_client, get_mock_settings, mock_get_user_data_response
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

    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
    app.dependency_overrides[get_user_data_session] = lambda: (
        MockUserDataServiceSession()
    )

    result = test_client.post("/api/products", json=body)
    assert result.status_code == 502


def test_post_get_products_unproccesable_input(test_client, get_mock_settings):
    app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings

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
