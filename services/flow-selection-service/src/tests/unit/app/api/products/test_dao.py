import pytest
import json
from fastapi import Response
from requests.exceptions import RetryError

from app.api.products.schema import FlowType
from app.api.products.dao import (
    get_products_by_flow_type,
    post_client,
    check_client_by_number,
)


def test_check_client_by_number_successful(get_mock_data_service_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return Response(status_code=200)

    result = check_client_by_number(
        phone_number="",
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert result == 200


def test_check_client_by_number_server_unavailable(get_mock_data_service_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    result = check_client_by_number(
        phone_number="",
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )
    assert result == 500


def test_post_client_successful(
    get_mock_data_service_settings, get_mock_user_data_create
):
    class MockUserDataSession:
        def put(self, *args, **kwargs):
            return Response(status_code=201)

    result = post_client(
        client=get_mock_user_data_create,
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert result == 201


def test_post_client_server_unavailable(
    get_mock_data_service_settings, get_mock_user_data_create
):
    class MockUserDataSession:
        def put(self, *args, **kwargs):
            raise RetryError()

    result = post_client(
        client=get_mock_user_data_create,
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert result == 500


def test_get_products_by_flow_type_pioneer_3(
    get_mock_data_service_settings, mock_pioneer_product_db_response
):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return self

        def json(self):
            return json.loads(mock_pioneer_product_db_response)

    result = get_products_by_flow_type(
        flow_type=FlowType.PIONEER,
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert len(result) == 3


def test_get_products_by_flow_type_repeater_3(
    get_mock_data_service_settings, mock_repeater_product_db_response
):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return self

        def json(self):
            return json.loads(mock_repeater_product_db_response)

    result = get_products_by_flow_type(
        flow_type=FlowType.REPEATER,
        settings=get_mock_data_service_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert len(result) == 3


def test_get_products_by_flow_type_service_unavailable(get_mock_data_service_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    with pytest.raises(RetryError):
        get_products_by_flow_type(
            flow_type=FlowType.REPEATER,
            settings=get_mock_data_service_settings,
            session=MockUserDataSession(),
            endpoint_data=None,
        )
